"""One Python callable per bundled PostgreSQL executable.

The set of callables is derived from the contents of ``pginstall/bin`` at
import time, so ``postgres_embedded.psql(...)``, ``postgres_embedded.pg_dump``,
``postgres_embedded.createdb`` and the rest exist without being enumerated by
hand. If the binaries are missing (a source checkout that has not been built
yet), the names still exist but raise a clear error when called -- importing
the package, and therefore ``prepare_pgdata`` and the pure helpers, keeps
working.
"""

from pathlib import Path
import logging
import platform
import subprocess
import sys
import tempfile
from typing import Callable, List, Optional

from .utils import redact_args

POSTGRES_BIN_PATH = Path(__file__).parent / "pginstall" / "bin"

_logger = logging.getLogger('postgres_embedded')

# Executables that take the data directory as ``-D``. Everything else (psql,
# pg_dump, createdb, pg_isready, ...) finds the server through -d/--dbname.
_PGDATA_ARG_EXES = frozenset({'initdb', 'pg_ctl', 'pg_resetwal'})

# pginstall/bin holds the server-side libraries on Windows; they are not
# programs. On POSIX the directory holds only executables.
_NON_EXECUTABLE_SUFFIXES = frozenset(
    {'.dll', '.lib', '.a', '.def', '.exp', '.pdb', '.txt', '.md'}
)

# Always present, even when the build is missing, so that
# ``from ._commands import initdb, pg_ctl`` never fails.
_ALWAYS = (
    'initdb', 'pg_ctl', 'pg_dump', 'pg_restore', 'psql',
    'postgres', 'createdb', 'dropdb', 'pg_isready',
    # Imported by postgres_server for the durability APIs. They have to exist
    # as names even in an unbuilt checkout, or `import postgres_embedded`
    # fails with ImportError instead of the build hint below.
    'pg_basebackup', 'pg_checksums', 'pg_dumpall', 'pg_upgrade',
)

_BUILD_HINT = (
    'PostgreSQL binaries are missing from {path}. This source checkout has not '
    'been built: run `make` at the repository root (see README, "How it is '
    'built"), or install the prebuilt wheel with `pip install postgres-embedded`.'
)


_WINDOWS = sys.platform == 'win32'


def executable(name : str) -> Path:
    """Path of one bundled executable, with the platform's suffix.

    The generated callables get this from the directory listing; code that
    builds a path by hand would otherwise look for ``pg_config`` on Windows,
    where the file is ``pg_config.exe`` and ``Path.exists()`` says no.
    """
    name = name.removesuffix('.exe')
    return POSTGRES_BIN_PATH / (f'{name}.exe' if _WINDOWS else name)


def create_command_function(pg_exe_name: str) -> Callable:
    """Wrap one bundled executable as a callable returning its stdout.

    ``name`` is the executable name without the Windows ``.exe`` suffix.
    """
    name = pg_exe_name.removesuffix('.exe')

    def command(args: List[str], pgdata: Optional[Path] = None, **kwargs) -> str:
        """
            Run a command with the given command line arguments.
            Args:
                args: The command line arguments to pass to the command as a
                    list of options as would be passed to `subprocess.run`.
                pgdata: The path to the data directory to use for the command.
                    Prepended as ``-D`` for the commands that take it; ignored
                    by the others, which need no data directory.
                kwargs: Additional keyword arguments to pass to
                    `subprocess.run`, eg user, timeout, check.

            Returns:
                The stdout of the command as a string.
        """
        args = list(args)
        if name in _PGDATA_ARG_EXES:
            assert pgdata is not None, f"pgdata must be provided for {name}"
            args = ['-D', str(pgdata)] + args

        full_command_line = [str(POSTGRES_BIN_PATH / pg_exe_name)] + args
        # The argv can carry a password (-v password=..., or a URI with one):
        # it is logged and attached to exceptions only in redacted form.
        safe_command_line = redact_args(full_command_line)

        with tempfile.TemporaryFile('w+') as stdout, tempfile.TemporaryFile('w+') as stderr:
            try:
                _logger.info("Running commandline:\n%s\nwith kwargs: `%s`", safe_command_line, kwargs)
                # NB: capture_output=True, as well as using stdout=subprocess.PIPE and stderr=subprocess.PIPE
                # can cause this call to hang, even with a time-out depending on the command, (pg_ctl)
                # so we use two temporary files instead
                result = subprocess.run(full_command_line, check=True, stdout=stdout, stderr=stderr, text=True,
                                        **kwargs)
                stdout.seek(0)
                stderr.seek(0)
                output = stdout.read()
                error = stderr.read()
                _logger.info("Successful postgres command %s with kwargs: `%s`\nstdout:\n%s\n---\nstderr:\n%s\n---\n",
                            safe_command_line, kwargs, output, error)
            except subprocess.CalledProcessError as err:
                stdout.seek(0)
                stderr.seek(0)
                output = stdout.read()
                error = stderr.read()
                _logger.error("Failed postgres command %s with kwargs: `%s`:\nerror:\n%s\nstdout:\n%s\n---\nstderr:\n%s\n---\n",
                            safe_command_line, kwargs, err.returncode, output,  error)
                # Same type, same return code, but the argv on it is redacted.
                raise subprocess.CalledProcessError(
                    err.returncode, safe_command_line, output, error) from err

        return output

    return command


def _missing_command(name: str) -> Callable:
    def command(*args, **kwargs) -> str:
        raise RuntimeError(_BUILD_HINT.format(path=POSTGRES_BIN_PATH))

    command.__name__ = name
    return command


def _iter_executables() -> List[Path]:
    if not POSTGRES_BIN_PATH.is_dir():
        return []
    executables = []
    for path in sorted(POSTGRES_BIN_PATH.iterdir()):
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        if suffix in _NON_EXECUTABLE_SUFFIXES:
            continue
        if platform.system() == 'Windows' and suffix != '.exe':
            continue
        executables.append(path)
    return executables


def _init() -> None:
    names = set()
    for path in _iter_executables():
        name = path.name.removesuffix('.exe')
        if not name or name in names:
            continue
        names.add(name)
        setattr(sys.modules[__name__], name, create_command_function(path.name))
    for name in _ALWAYS:
        if name not in names:
            names.add(name)
            setattr(sys.modules[__name__], name, _missing_command(name))
    globals()['__all__'] = sorted(names)


_init()
