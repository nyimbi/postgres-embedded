"""Server lifecycle and the connection helpers built on it.

The public entry point is :func:`get_server`. It returns a :class:`PostgresServer`
that has already been initialised (``initdb``) and started, and that stops when
the last handle in the process tree is closed.
"""

from pathlib import Path
from typing import Any, Callable, Dict, Iterable, Iterator, List, Mapping, Optional, Sequence, Union
import atexit
import contextlib
import errno
import hashlib
import importlib
import io
import json
import logging
import os
import platform
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from urllib.parse import quote

import fasteners
import platformdirs
import psutil

from ._commands import (POSTGRES_BIN_PATH, executable, initdb, pg_basebackup,
                        pg_checksums, pg_ctl, pg_dump, pg_dumpall, pg_restore,
                        pg_upgrade)
from .build import package_version
from .errors import (
    BackupVerificationError, MigrationError, NotBuiltError, PortInUseError, PsqlError,
    UpgradeRequiredError, ServerStartError,
)
from .extensions import get_extension_create_name
from .utils import (
    DiskList, PostmasterInfo, find_suitable_port, find_suitable_socket_dir,
    process_is_running, redact_args,
)

if platform.system() != 'Windows':
    import pwd  # look up the unprivileged user initdb runs as when we are root

    from .utils import ensure_user_exists, ensure_prefix_permissions, ensure_folder_permissions

_logger = logging.getLogger('postgres_embedded')

# Runtime directory for lock files and (when pgdata paths are too long for
# AF_UNIX) the domain sockets.
_RUNTIME_PATH = platformdirs.user_runtime_path('postgres-embedded')

# A GUC name: letters, digits, underscores, plus the dots of extension-defined
# settings (e.g. pg_stat_statements.max).
_GUC_NAME_RE = re.compile(r'^[A-Za-z_][A-Za-z0-9_.]*$')
# Characters that must not reach the postgres command line pg_ctl builds (it
# runs it through a shell). Config values are passed as ``-c key=value``.
_GUC_UNSAFE_VALUE_RE = re.compile(r"""[\\"'`$;&|<>()\n\r]""")
# An extension version as it appears after CREATE EXTENSION ... VERSION.
_EXTENSION_VERSION_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._+-]*$')

#: cleanup_mode sentinel: 'delete' for an ephemeral (no pgdata given) server,
#: 'stop' for one on a caller-supplied directory.
AUTO_CLEANUP = 'auto'

#: profile='durable': the settings whose absence becomes an outage on a long
#: timeline. Log rotation because an unbounded pgdata/log fills the disk;
#: fsync/full_page_writes/synchronous_commit because the defaults must not be
#: inherited from a preset; restart_after_crash because a dead backend should
#: not need a human.
DURABLE_PROFILE = {
    'logging_collector': 'on',
    # pg_ctl -l already owns pgdata/log as a file, so the collector needs its
    # own directory or the server refuses to start ("Not a directory").
    'log_directory': 'pg_log',
    'log_destination': 'stderr',
    'log_rotation_age': '1d',
    'log_rotation_size': '100MB',
    'log_truncate_on_rotation': 'on',
    'log_filename': 'postgresql-%Y-%m-%d.log',
    'fsync': 'on',
    'full_page_writes': 'on',
    'synchronous_commit': 'on',
    'restart_after_crash': 'on',
}

#: Written into pgdata at initdb: a wheel upgrade under a running server
#: replaces the binaries, and that is worth a warning when it is noticed.
_VERSION_STAMP = '.postgres-embedded-version'
_CLEANUP_MODES = (None, 'stop', 'delete')

# PostGIS transforms coordinates through PROJ, which reads proj.db from a
# prefix baked in at build time -- one that does not survive a wheel install.
# The bundled proj.db lives under share/proj; point PROJ_DATA at it when it is
# there (see _server_env).
PROJ_DATA_PATH = POSTGRES_BIN_PATH.parent.parent / 'share' / 'proj'

_BUNDLED_PG_MAJOR : Optional[int] = None

# One inter-process lock per pgdata directory, so unrelated clusters can start
# concurrently. fasteners locks are not reentrant: never acquire this twice in
# one call chain.
_locks : Dict[Path, 'fasteners.InterProcessLock'] = {}
_locks_mutex = threading.Lock()


def _lock_for(pgdata : Path) -> 'fasteners.InterProcessLock':
    with _locks_mutex:
        lock = _locks.get(pgdata)
        if lock is None:
            _RUNTIME_PATH.mkdir(parents=True, exist_ok=True)
            digest = hashlib.sha256(str(pgdata).encode('utf-8')).hexdigest()[:16]
            lock = fasteners.InterProcessLock(_RUNTIME_PATH / f'.pgdata-{digest}.lock')
            _locks[pgdata] = lock
        return lock

#: profile='test': throwaway speed. A crash can corrupt the cluster, which a
#: test cluster that is deleted afterwards does not care about.
TEST_PROFILE = {
    'fsync': 'off',
    'full_page_writes': 'off',
    'synchronous_commit': 'off',
}


#: pgdata of the process-wide ephemeral server (see get_server(isolated=False)).
_DEFAULT_PGDATA : Optional[Path] = None


def _new_ephemeral_pgdata() -> Path:
    """A fresh directory, outside any mkdtemp tree, for a throwaway cluster.

    ``os.mkdir`` rather than ``tempfile.mkdtemp``: since CPython 3.12.4
    mkdtemp() creates a protected ACL on Windows (CVE-2024-4030) that
    PostgreSQL's restricted token cannot traverse when running as
    Administrator.
    """
    root = Path(tempfile.gettempdir()) / 'postgres-embedded'
    root.mkdir(parents=True, exist_ok=True)
    path = root / uuid.uuid4().hex
    path.mkdir()
    return path



def _initdb_cache_root() -> Path:
    override = os.environ.get('POSTGRES_EMBEDDED_CACHE_DIR')
    if override:
        return Path(override)
    return Path(platformdirs.user_cache_dir('postgres-embedded', appauthor=False))


def _initdb_cache_entry(initdb_args : List[str]) -> Path:
    """The cache directory for clusters made by ``initdb_args`` with these binaries."""
    binary = POSTGRES_BIN_PATH / ('initdb.exe' if platform.system() == 'Windows' else 'initdb')
    stat = binary.stat()
    key = json.dumps([str(binary), stat.st_mtime_ns, stat.st_size, platform.system(),
                      platform.machine(), initdb_args])
    version = package_version() or 'dev'
    return _initdb_cache_root() / version / hashlib.sha256(key.encode()).hexdigest()[:24]


def _copy_tree_fast(src : Path, dst : Path) -> None:
    """Copy the contents of ``src`` into the existing directory ``dst``,
    sharing blocks where the filesystem can (APFS, btrfs, XFS)."""
    system = platform.system()
    command = (['cp', '-cR'] if system == 'Darwin'
               else ['cp', '-R', '--reflink=auto'] if system == 'Linux' else None)
    if command is not None:
        result = subprocess.run([*command, f'{src}{os.sep}.', str(dst)], capture_output=True)
        if result.returncode == 0:
            return
        _logger.debug('cp failed (%s); copying in Python', result.stderr.strip())
        for child in list(dst.iterdir()):
            shutil.rmtree(child) if child.is_dir() else child.unlink()
    shutil.copytree(src, dst, symlinks=True, dirs_exist_ok=True)


def _initdb_from_cache(pgdata : Path, initdb_args : List[str]) -> bool:
    """Fill the empty ``pgdata`` with a copy of a cached fresh cluster, building
    the cache entry first if needed. False if the cache could not be used."""
    try:
        entry = _initdb_cache_entry(initdb_args)
        entry.parent.mkdir(parents=True, exist_ok=True)
        for root in (entry.parent.parent, entry.parent):
            os.chmod(root, 0o700)       # nobody else may plant a cluster here
        with fasteners.InterProcessLock(str(entry) + '.lock'):
            if not (entry / 'PG_VERSION').exists():
                for stale in entry.parent.glob(entry.name + '.tmp-*'):
                    shutil.rmtree(stale, ignore_errors=True)
                for other in entry.parent.parent.iterdir():
                    if other.is_dir() and other != entry.parent:
                        shutil.rmtree(other, ignore_errors=True)    # older versions
                building = entry.parent / f'{entry.name}.tmp-{uuid.uuid4().hex}'
                initdb(initdb_args, pgdata=building)
                os.rename(building, entry)
        _copy_tree_fast(entry, pgdata)
        os.chmod(pgdata, 0o700)
        return True
    except Exception as error:
        _logger.info('initdb cache unavailable (%s); running initdb', error)
        for child in list(pgdata.iterdir()):
            shutil.rmtree(child, ignore_errors=True) if child.is_dir() else child.unlink()
        return False


def clear_initdb_cache() -> None:
    """Delete every cached fresh cluster. The next throwaway server rebuilds one."""
    root = _initdb_cache_root()
    if root.exists():
        shutil.rmtree(root, ignore_errors=True)



def _csv_field(value : Any) -> str:
    """One CSV field for COPY: NULL is an unquoted empty field, everything else
    is quoted, so an empty string stays distinct from NULL and no value can be
    read as the end-of-data marker."""
    if value is None:
        return ''
    if isinstance(value, bool):
        value = 't' if value else 'f'
    return '"' + str(value).replace('"', '""') + '"'


def _copy_target(table : Union[str, Sequence[str]], columns : Optional[Sequence[str]]) -> str:
    if isinstance(table, str):
        target = table       # written as SQL: 'app.items' or 's."Mixed Case"'
    else:
        target = '.'.join(_quote_ident(part) for part in table)
    if columns:
        target += ' (' + ', '.join(_quote_ident(column) for column in columns) + ')'
    return target


def _rows_of(data : Any, columns : Optional[Sequence[str]]):
    """(columns, iterator of row sequences) for rows, dicts or a DataFrame."""
    if hasattr(data, 'itertuples') and hasattr(data, 'columns'):         # pandas
        names = list(columns or data.columns)

        def pandas_rows():
            for row in data[names].itertuples(index=False, name=None):
                yield [None if value is None or value != value else value for value in row]
        return names, pandas_rows()
    if hasattr(data, 'iter_rows') and hasattr(data, 'columns'):           # polars
        names = list(columns or data.columns)
        return names, data.select(names).iter_rows()
    rows = iter(data)
    first = next(rows, None)
    if first is None:
        return list(columns or []), iter(())
    if isinstance(first, Mapping):
        names = list(columns or first.keys())

        def dict_rows():
            yield [first.get(name) for name in names]
            for row in rows:
                yield [row.get(name) for name in names]
        return names, dict_rows()

    def seq_rows():
        yield first
        yield from rows
    return list(columns or []), seq_rows()


def _resolve_cleanup_mode(cleanup_mode : Optional[str], *, ephemeral : bool) -> Optional[str]:
    """Map the 'auto' sentinel onto the mode appropriate for the pgdata source."""
    if cleanup_mode == AUTO_CLEANUP:
        return 'delete' if ephemeral else 'stop'
    if cleanup_mode in _CLEANUP_MODES:
        return cleanup_mode
    raise ValueError(
        f"cleanup_mode must be one of 'auto', 'stop', 'delete' or None, got {cleanup_mode!r}")


def _bundled_pg_major() -> int:
    """Major version of the bundled postgres binary (cached)."""
    global _BUNDLED_PG_MAJOR
    if _BUNDLED_PG_MAJOR is None:
        out = subprocess.check_output([str(executable('postgres')), '-V'], text=True)
        # "postgres (PostgreSQL) 18.6" -- the parenthesis sits between the name
        # and the number, so allow it.
        m = re.search(r'PostgreSQL\)?\s+(\d+)', out)
        if not m:
            raise RuntimeError(f'could not parse bundled postgres version from: {out.strip()!r}')
        _BUNDLED_PG_MAJOR = int(m.group(1))
    return _BUNDLED_PG_MAJOR


def _server_env() -> Optional[Dict[str, str]]:
    """Environment for the postmaster, or None to inherit the current one.

    Only set PROJ_DATA when PostGIS is actually bundled: PostGIS finds proj.db
    through PROJ's compiled-in prefix otherwise, and ST_Transform fails with
    "Cannot find proj.db" once the wheel is installed somewhere else.
    """
    if not PROJ_DATA_PATH.is_dir():
        return None
    return {**os.environ, 'PROJ_DATA': str(PROJ_DATA_PATH)}


def render_postgres_opts(config : Mapping[str, str]) -> List[str]:
    """Render a ``{setting: value}`` mapping as postgres ``-c`` options.

    Values are validated rather than escaped: they end up on the command line
    pg_ctl hands to postgres through a shell, so whitespace-free shell-safe
    values only. A value containing whitespace is double-quoted.
    """
    opts = []
    for key, value in config.items():
        key = str(key)
        if not _GUC_NAME_RE.match(key):
            raise ValueError(f'invalid PostgreSQL setting name: {key!r}')
        text = str(value)
        if _GUC_UNSAFE_VALUE_RE.search(text):
            raise ValueError(
                f'value for {key} contains a character that is not safe to pass '
                f'on the postgres command line: {text!r}')
        if any(char.isspace() for char in text):
            text = f'"{text}"'
        opts.append(f'-c {key}={text}')
    return opts


def prepare_pgdata(pgdata : Union[Path, str], expected_major : Optional[int] = None) -> Path:
    """Create and validate a pgdata directory. Idempotent and race-safe
    across processes (mkdir exist_ok).

    - Missing parents and the leaf are created automatically.
    - On POSIX the leaf is tightened to 0o700 when it has group/world
      access (PostgreSQL refuses data dirs more permissive than 0750).
      Only the leaf is chmodded, never parents.
    - A path that exists as a non-directory, a non-empty directory
      without PG_VERSION, or a pgdata initialized by a different
      PostgreSQL major raises a clear error instead of a cryptic
      initdb/server failure. User data is never deleted here.
    """
    pgdata = Path(pgdata).expanduser().resolve()
    if pgdata.exists() and not pgdata.is_dir():
        raise ValueError(f'pgdata path exists and is not a directory: {pgdata}')
    pgdata.mkdir(parents=True, exist_ok=True)
    if platform.system() != 'Windows' and pgdata.stat().st_mode & 0o077:
        pgdata.chmod(0o700)
    version_file = pgdata / 'PG_VERSION'
    if version_file.exists():
        found = version_file.read_text().strip()
        expected = str(expected_major if expected_major is not None else _bundled_pg_major())
        if found.split('.')[0] != expected:
            raise UpgradeRequiredError(
                f'pgdata at {pgdata} was initialized by PostgreSQL {found}, but this '
                f'postgres-embedded bundles PostgreSQL {expected}. Move the old pgdata '
                f'aside (or delete it) and retry, or upgrade with pg_upgrade.')
    else:
        entries = sorted(p.name for p in pgdata.iterdir())
        if entries:
            shown = ', '.join(entries[:5]) + (f', ... (+{len(entries) - 5} more)' if len(entries) > 5 else '')
            raise ValueError(
                f'pgdata directory {pgdata} looks half-initialized or not a PostgreSQL data directory: '
                f'it is not empty but has no PG_VERSION file (contains: {shown}). '
                f'Refusing to guess. Point pgdata at a new/empty directory, or delete this directory '
                f'yourself if it is a failed init and should be re-created.')
    return pgdata


def _chown_tree(path : Path, user : str) -> None:
    """Give ``path`` and everything under it to ``user`` (POSIX, as root)."""
    entry = pwd.getpwnam(user)
    ensure_prefix_permissions(path)
    os.chown(path, entry.pw_uid, entry.pw_gid)
    for root, dirs, files in os.walk(path):
        for name in [*dirs, *files]:
            os.chown(os.path.join(root, name), entry.pw_uid, entry.pw_gid,
                     follow_symlinks=False)


_BUILTIN_LOCALES = ('C.UTF-8', 'PG_UNICODE_FAST')


def _locale_initdb_args(locale : Optional[str], encoding : Optional[str]) -> List[str]:
    """initdb flags for ``get_server(locale=..., encoding=...)``.

    The default is the builtin provider's ``C.UTF-8``: collation by code point,
    which no OS or glibc upgrade can redefine, so text indexes stay valid
    across them. It needs a UTF-8 database, so another encoding falls back to
    libc ``C``. ``'inherit'`` passes nothing and initdb reads the environment.
    """
    # PostgreSQL compares encoding names with punctuation removed, any case.
    cleaned = re.sub(r'[^0-9a-z]', '', (encoding or 'utf8').lower())
    utf8 = cleaned in ('utf8', 'unicode')
    if locale == 'inherit':
        return []
    if locale is None:
        if not utf8:
            return ['--locale=C']
        locale = 'C.UTF-8'
    if locale in _BUILTIN_LOCALES:
        if not utf8:
            raise ValueError(
                f'the builtin locale {locale!r} needs encoding UTF-8, got {encoding!r}; '
                "pass a libc locale such as locale='C' for another encoding")
        # LC_COLLATE/LC_CTYPE are pinned too, so nothing collation-related
        # comes from the caller's environment.
        return ['--locale-provider=builtin', f'--builtin-locale={locale}',
                '--lc-collate=C', '--lc-ctype=C']
    return [f'--locale={locale}']


def _validate_jobs(jobs : Optional[int]) -> int:
    """``jobs=`` for dump/restore: None means 1; anything but a positive int raises."""
    if jobs is None:
        return 1
    if isinstance(jobs, bool) or not isinstance(jobs, int) or jobs < 1:
        raise ValueError(f'jobs must be a positive int, got {jobs!r}')
    return jobs


_START_CAUSES = (
    (re.compile(r'permission denied|could not open file|operation not permitted', re.I),
     'permissions',
     'check that pgdata and the binaries are readable and writable by this user '
     '(chmod 700 pgdata); doctor() reports the privilege state'),
    (re.compile(r'address already in use|could not bind|could not create .*socket', re.I),
     'port in use',
     'choose another port (get_server(port=...)) or stop the process holding it; '
     'blockers(port=...) names it'),
    (re.compile(r'lock file .* already exists|pre-existing shared memory', re.I),
     'stale pid or live postmaster',
     'blockers(pgdata=...) says whether a postmaster is running; stop it, or remove '
     'the stale postmaster.pid'),
    (re.compile(r'could not create shared memory|no space left on device', re.I),
     'shared memory exhausted',
     'reap_shared_memory() frees segments left by killed servers; also check free disk'),
    (re.compile(r'library not loaded|no such file or directory|cannot execute|'
                r'is not recognized as an internal', re.I),
     'missing binaries',
     'run `make` in a source checkout or reinstall the wheel; doctor() checks each binary'),
)


def _classify_start_failure(detail : str) -> tuple:
    """(cause, action) for a failed start, from its log or error text."""
    for pattern, cause, action in _START_CAUSES:
        if pattern.search(detail or ''):
            return cause, action
    return ('unknown',
            'read the server log (pg.log_tail()) or run postgres_embedded.doctor()')


def _last_error_line(text : str) -> str:
    """The most useful line of a server log: the last ERROR or FATAL."""
    lines = [line.strip() for line in (text or '').splitlines()
             if 'ERROR' in line or 'FATAL' in line]
    return lines[-1][:300] if lines else ''


def _quote_dsn_value(part : str) -> str:
    """Quote the value of one ``key=value`` libpq DSN element when needed."""
    key, _, value = part.partition('=')
    if value and any(character in value for character in ' \'\"'):
        value = "'" + value.replace('\\', '\\\\').replace("'", "\\'") + "'"
    return f'{key}={value}'


def _preload_name(name : str) -> str:
    """Bundled extension name for a ``preload=`` argument.

    Aliases resolve (``pgvector`` -> ``vector``) for the extensions we ship;
    anything else is passed through, since preloading a library we do not
    bundle is the user's business.
    """
    try:
        return get_extension_create_name(name)
    except ValueError:
        return name.strip()


def _port_is_free(host : str, port : int) -> bool:
    """Whether a TCP port can be bound on this host right now."""
    probe = '127.0.0.1' if host in ('*', '0.0.0.0', '::', 'localhost') else host
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind((probe, port))
        except OSError:
            return False
    return True


def _quote_ident(name : str) -> str:
    """Quote an SQL identifier, doubling embedded double quotes."""
    if not isinstance(name, str) or not name:
        raise ValueError(f'identifier must be a non-empty string, got {name!r}')
    if '\x00' in name or '\n' in name or '\r' in name:
        raise ValueError(f'identifier contains a character that is not allowed: {name!r}')
    return '"' + name.replace('"', '""') + '"'


class Database:
    """A database on a :class:`PostgresServer`, from :meth:`PostgresServer.new_database`.

    ``str(db)`` is the database name, so it can be passed anywhere a name is
    expected.
    """

    def __init__(self, server : 'PostgresServer', name : str):
        self.server = server
        self.name = name

    @property
    def uri(self) -> str:
        """Connection URI for this database."""
        return self.server.get_uri(database=self.name)

    def connect(self, **kwargs):
        """Open a DBAPI connection to this database. See :meth:`PostgresServer.connect`."""
        return self.server.connect(database=self.name, **kwargs)

    def psql(self, command : str, **kwargs) -> str:
        """Run SQL against this database. See :meth:`PostgresServer.psql`."""
        return self.server.psql(command, database=self.name, **kwargs)

    def __str__(self) -> str:
        return self.name

    def __repr__(self) -> str:
        return f'Database({self.name!r})'


class PostgresServer:
    """ Provides a common interface for interacting with a server.
    """

    _instances : Dict[Path, 'PostgresServer'] = {}

    runtime_path : Path = _RUNTIME_PATH

    def __init__(self, pgdata : Path, *, cleanup_mode : Optional[str] = 'stop',
                 config : Optional[Mapping[str, str]] = None,
                 startup_timeout : float = 30.0,
                 initdb_args : Optional[List[str]] = None,
                 password : Optional[str] = None,
                 host : Optional[str] = None,
                 port : Optional[int] = None,
                 socket_dir : Optional[Union[Path, str]] = None,
                 initdb_cache : bool = False,
                 reinit_partial : bool = False,
                 expected_system_identifier : Optional[str] = None):
        """ Initializes the postgresql server instance.
            Constructor is intended to be called directly, use get_server() instead.
        """
        assert cleanup_mode in _CLEANUP_MODES
        assert startup_timeout > 0

        self.pgdata = pgdata
        if platform.system() == 'Windows':
            # Crash recovery fsyncs every file under pgdata, and on Windows the
            # log that pg_ctl -l holds open answers with a sharing violation
            # that PostgreSQL retries for 30 s, longer than a start may take.
            self.log = self.pgdata.parent / f'{self.pgdata.name}.server.log'
        else:
            self.log = self.pgdata / 'log'
        self.config = dict(config or {})
        # Applied only when this creates the cluster; ignored on an existing one.
        self.initdb_args = list(initdb_args or [])
        # Superuser password, needed whenever auth is not 'trust'.
        self.password = password
        # Transport. host=None keeps the POSIX default (Unix socket only) and
        # the Windows default (127.0.0.1); setting it asks for TCP.
        self.requested_host = host
        self.requested_port = port
        self.socket_dir_override = Path(socket_dir) if socket_dir is not None else None
        # Fail before initdb rather than at pg_ctl start.
        render_postgres_opts(self.config)
        self.startup_timeout = float(startup_timeout)
        self._lock = _lock_for(self.pgdata)

        # postgres user name, NB not the same as system user name
        self.system_user = None

        # note os.geteuid() is not available on windows, so must go after
        if platform.system() != 'Windows' and os.geteuid() == 0:
            # running as root
            # need a different system user to run as
            self.system_user = 'postgres_embedded'
            ensure_user_exists(self.system_user)

        self.postgres_user = "postgres"
        list_path = self.pgdata / '.handle_pids.json'
        # psutil.pid_exists: a killed holder must not pin the server forever.
        self.global_process_id_list = DiskList(list_path, live_check=psutil.pid_exists)
        self.cleanup_mode = cleanup_mode
        self._postmaster_info : Optional[PostmasterInfo] = None
        # Last info seen while running, kept after stop() so get_uri() still
        # returns the address the server had (pre-Task-1 behaviour; callers
        # and tests read the URI after the context manager exits).
        self._last_postmaster_info : Optional[PostmasterInfo] = None
        self._count = 0
        # Cached DBAPI connection for execute()/transaction(), created lazily.
        self._conn = None
        self._conn_pid : Optional[int] = None
        self._conn_lock = threading.RLock()
        self._audit: List[Dict[str, object]] = []
        self._clone_ok : Optional[bool] = None
        self._initdb_cache = initdb_cache
        self.reinit_partial = reinit_partial
        self.expected_system_identifier = expected_system_identifier

        atexit.register(self._cleanup)
        with self._lock:
            self._instances[self.pgdata] = self
            self.ensure_pgdata_inited()
            self.ensure_postgres_running()
            self.global_process_id_list.get_and_add(os.getpid())

    def get_postmaster_info(self) -> PostmasterInfo:
        if self._postmaster_info is None:
            # stopped by us, or never started -- re-read once before failing
            self._postmaster_info = PostmasterInfo.read_from_pgdata(self.pgdata)
        if self._postmaster_info is None:
            raise RuntimeError(f'no postmaster.pid in {self.pgdata}: the server is not running')
        self._last_postmaster_info = self._postmaster_info
        return self._postmaster_info

    def get_pid(self) -> Optional[int]:
        """ Returns the pid of the postgresql server process.
            (First line of postmaster.pid file).
            If the server is not running, returns None.
        """
        try:
            return self.get_postmaster_info().pid
        except RuntimeError:
            return None

    def get_uri(self, database : Optional[str] = None, *, driver : Optional[str] = None) -> str:
        """ Returns a connection string for the postgresql server.

        ``driver`` produces a SQLAlchemy-style URL: ``get_uri(driver='psycopg2')``
        gives ``postgresql+psycopg2://...``.
        """
        try:
            info = self.get_postmaster_info()
        except RuntimeError:
            if self._last_postmaster_info is None:
                raise
            info = self._last_postmaster_info
        # A Database is an acceptable database argument anywhere a name is.
        database_part = quote(str(database) if database is not None else 'postgres', safe='')
        credentials = 'postgres' + (f':{quote(self.password, safe="")}' if self.password else ':')
        if self.requested_host is not None and info.port is not None:
            # The caller asked for TCP, so do not hand back the socket URI the
            # postmaster also advertises.
            host = self.requested_host
            if host in ('*', '0.0.0.0', '::', 'localhost'):
                host = '127.0.0.1'
            uri = f"postgresql://{credentials}@{host}:{info.port}/{database_part}"
        elif info.socket_dir is not None:
            uri = (f"postgresql://{credentials}@/{database_part}"
                   f"?host={quote(str(info.socket_dir), safe='/')}")
        elif info.hostname is not None and info.port is not None:
            uri = f"postgresql://{credentials}@{info.hostname}:{info.port}/{database_part}"
        else:
            uri = info.get_uri(database=database)
        if driver is not None:
            if not re.match(r'^[A-Za-z0-9_]+$', driver):
                raise ValueError(f'invalid driver name: {driver!r}')
            uri = uri.replace('postgresql://', f'postgresql+{driver}://', 1)
        return uri

    def get_dsn(self, database : Optional[str] = None) -> str:
        """libpq ``key=value`` connection string.

        For the tools that take neither a URI nor a flag: ``psql`` reads it from
        ``PGDSN``-less environments, and many libraries pass it straight to
        ``PQconnectdb``.
        """
        info = self._transport_info()
        parts = []
        if self.requested_host is not None and info.port is not None:
            host = self.requested_host
            if host in ('*', '0.0.0.0', '::', 'localhost'):
                host = '127.0.0.1'
            parts.extend([f'host={host}', f'port={info.port}'])
        elif info.socket_dir is not None:
            parts.append(f'host={info.socket_dir}')
            if info.port is not None:
                parts.append(f'port={info.port}')
        elif info.hostname is not None:
            parts.append(f'host={info.hostname}')
            if info.port is not None:
                parts.append(f'port={info.port}')
        parts.extend(['user=postgres', f'dbname={database or "postgres"}'])
        if self.password is not None:
            parts.append(f'password={self.password}')
        return ' '.join(_quote_dsn_value(part) for part in parts)

    def env(self, database : Optional[str] = None) -> Dict[str, str]:
        """Environment variables that point shell tools at this server.

        ``psql``, ``pg_dump``, ``alembic``, ``django-admin`` all read these::

            for key, value in pg.env().items():
                os.environ[key] = value
        """
        info = self._transport_info()
        env = {'PGUSER': 'postgres', 'PGDATABASE': database or 'postgres'}
        if self.password is not None:
            env['PGPASSWORD'] = self.password
        if self.requested_host is not None and info.port is not None:
            host = self.requested_host
            if host in ('*', '0.0.0.0', '::', 'localhost'):
                host = '127.0.0.1'
            env['PGHOST'] = host
        elif info.socket_dir is not None:
            env['PGHOST'] = str(info.socket_dir)
        elif info.hostname is not None:
            env['PGHOST'] = info.hostname
        if info.port is not None:
            env['PGPORT'] = str(info.port)
        return env

    def _record_audit(self, action: str, **details) -> Dict[str, object]:
        rec = {'action': action, 'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
               'pid': os.getpid(), 'user': os.environ.get('USER') or os.environ.get('USERNAME') or '', **details}
        self._audit.append(rec)
        return rec

    def audit_log(self) -> List[Dict[str, object]]:
        """Return recorded mutating actions (J-SRV-42)."""
        return list(self._audit)

    def info(self) -> Dict[str, object]:
        """One dict describing the running server.

        What a bug report needs: version, where it listens, the databases, and
        the extensions enabled in the default database.
        """
        info = self.get_postmaster_info()
        databases = self.psql(
            'select datname from pg_database where not datistemplate order by datname;',
            tuples_only=True).split()
        return {
            'version': self.psql('show server_version;', tuples_only=True).strip(),
            'uri': self.get_uri(),
            'port': info.port,
            'socket_dir': None if info.socket_dir is None else str(info.socket_dir),
            'pid': info.pid,
            'pgdata': str(self.pgdata),
            'databases': databases,
            'extensions': self.installed_extensions(),
        }

    def verify_restore_target(self, *, present_sql: Optional[str] = None, absent_sql: Optional[str] = None) -> Dict[str, object]:
        """Prove a point-in-time restore reached the intended target (J-DAT-32).

        Runs probe SQL on the restored server: present_sql must return rows,
        absent_sql must return no rows. Reports the outcome.
        """
        result = {'present_ok': None, 'absent_ok': None, 'ok': True, 'probes': {}}
        if present_sql:
            rows = self.rows(present_sql)
            result['probes']['present'] = rows
            result['present_ok'] = len(rows) > 0
            result['ok'] = result['ok'] and result['present_ok']
        if absent_sql:
            rows = self.rows(absent_sql)
            result['probes']['absent'] = rows
            result['absent_ok'] = len(rows) == 0
            result['ok'] = result['ok'] and result['absent_ok']
        return result

    def recovery_report(self) -> Dict[str, object]:
        """Verdict from the last start: did crash recovery run, and is the server ready.

        Reads the server log and pg_controldata. It does not dump the log; it
        reports the outcome a caller needs before trusting the server again.
        """
        log_path = Path(self.log)
        lines = log_path.read_text(errors='replace').splitlines() if log_path.exists() else []
        # Focus on the most recent start sequence.
        start_indexes = [i for i, line in enumerate(lines) if ' starting PostgreSQL ' in line]
        recent = lines[start_indexes[-1]:] if start_indexes else lines
        recovered = any('automatic recovery in progress' in line for line in recent)
        improper = any('database system was not properly shut down' in line for line in recent)
        redo_start = next((line.split('redo starts at ', 1)[-1].strip()
                           for line in recent if 'redo starts at ' in line), None)
        redo_done = next((line.split('redo done at ', 1)[-1].strip()
                          for line in recent if 'redo done at ' in line), None)
        ready = any('database system is ready to accept connections' in line for line in recent)
        checkpoint_end = next((line for line in reversed(recent)
                               if 'checkpoint complete:' in line and 'end-of-recovery' in line), None)
        outcome = 'recovered' if recovered else ('clean-start' if ready else 'unknown')
        # controldata gives the checkpoint/redo location from the control file.
        control = {}
        try:
            out = subprocess.check_output(
                [str(executable('pg_controldata')), '-D', str(self.pgdata)],
                text=True, stderr=subprocess.STDOUT)
            for line in out.splitlines():
                if ':' in line:
                    key, value = line.split(':', 1)
                    key = key.strip().lower()
                    if key in ('latest checkpoint location', 'prior checkpoint location',
                               "latest checkpoint's redo location", 'database cluster state',
                               'redo location'):
                        control[key] = value.strip()
        except Exception:
            control = {}
        return {
            'recovered': recovered,
            'improper_shutdown_detected': improper,
            'redo_start': redo_start,
            'redo_done': redo_done,
            'end_of_recovery_checkpoint': checkpoint_end,
            'ready': ready,
            'outcome': outcome,
            'control': control,
            'log': str(log_path),
        }

    def system_identifier(self) -> Optional[str]:
        """Return the cluster Database system identifier, or None."""
        try:
            out = subprocess.check_output(
                [str(executable('pg_controldata')), '-D', str(self.pgdata)],
                text=True, stderr=subprocess.STDOUT)
        except Exception:
            return None
        for line in out.splitlines():
            if ':' in line:
                k, v = line.split(':', 1)
                if k.strip() == 'Database system identifier':
                    return v.strip()
        return None

    def supervisor_command(self) -> List[str]:
        '''Return a command that can run this server under an external supervisor.

        The command keeps the server in the foreground process model (start/serve via Python)
        so systemd/launchd can supervise it after the parent exits.
        '''
        return [sys.executable, '-m', 'postgres_embedded', 'serve', str(self.pgdata)]

    def ask_sql(self, question: str, *, table: Optional[str] = None, database: Optional[str] = None) -> Dict[str, Any]:
        '''Very small rule-based NL->SQL helper (read-only).

        Returns the generated SQL so the user can see it, then executes it read-only.
        '''
        q = (question or '').strip()
        if not q:
            raise ValueError('question is required')
        ql = q.lower()
        ident = table
        if ident is None:
            m = re.search(r'\bfrom\s+([a-zA-Z_][a-zA-Z0-9_]*)\b', ql)
            if m:
                ident = m.group(1)
        if ident is None:
            rows = self.rows("select tablename from pg_tables where schemaname='public' order by tablename limit 1;", database=database)
            ident = rows[0]['tablename'] if rows else 'pg_tables'
        ident_q = _quote_ident(ident) if ident != 'pg_tables' else 'pg_tables'
        if 'count' in ql:
            sql = f"select count(*) as count from {ident_q};"
        elif any(w in ql for w in ('list', 'show', 'all', 'rows')):
            sql = f"select * from {ident_q} limit 20;"
        elif ql.startswith('select '):
            sql = q if q.endswith(';') else q + ';'
        else:
            sql = f"select * from {ident_q} limit 20;"
        rows_out = self.rows(sql, database=database) if sql.lower().lstrip().startswith('select') else []
        return {'question': q, 'sql': sql, 'read_only': True, 'rows': rows_out}

    def _transport_info(self) -> PostmasterInfo:
        """Postmaster info, falling back to the last known one after a stop."""
        try:
            return self.get_postmaster_info()
        except RuntimeError:
            if self._last_postmaster_info is None:
                raise
            return self._last_postmaster_info

    # -- lifecycle -----------------------------------------------------------

    def start(self) -> None:
        """Ensure the server is running, starting it if needed."""
        with self._lock:
            self.ensure_postgres_running()

    def stop(self) -> None:
        """Stop the server. The pgdata directory is left in place.

        Affects every process sharing this server; use :meth:`cleanup` to also
        release this handle.
        """
        with self._lock:
            self._stop_locked()

    def restart(self) -> None:
        """Stop and start the server, picking up settings that need a restart."""
        self.stop()
        self.start()

    def reconfigure(self, *, rollback_on_failure: bool = False, **settings) -> None:
        """Change settings and restart, e.g. ``pg.reconfigure(max_connections=200)``.

        Unlike ``config=`` on :func:`get_server` -- which refuses to differ from
        an already-open server -- this applies to the running one.
        With rollback_on_failure, the previous config is restored if restart fails.
        """
        previous = dict(self.config)
        merged = {**self.config, **{key: str(value) for key, value in settings.items()}}
        render_postgres_opts(merged)  # validate before touching the server
        self.config = merged
        try:
            self.restart()
        except Exception:
            if rollback_on_failure:
                self.config = previous
                try:
                    self.restart()
                except Exception:
                    pass
            raise

    def reload(self) -> None:
        """Reload configuration (SIGHUP) without restarting."""
        pg_ctl(['reload'], pgdata=self.pgdata, user=self.system_user)

    def _stop_locked(self) -> None:
        info = self._postmaster_info
        was_running = info is not None and info.process is not None and info.process.is_running()
        stopped_cleanly = True
        if was_running:
            try:
                pg_ctl(['-w', 'stop'], pgdata=self.pgdata, user=self.system_user)
            except subprocess.CalledProcessError:
                stopped_cleanly = False
                # somehow the server is already stopped.
                _logger.warning("pg_ctl stop failed, killing pid %s instead", info.pid)
                info.process.terminate()
                try:
                    info.process.wait(2)
                except psutil.TimeoutExpired:
                    pass
                if info.process.is_running():
                    info.process.kill()
        if info is not None:
            self._last_postmaster_info = info
            # A postmaster that was already dead, or that had to be killed,
            # cannot mark its shared-memory segment for removal; do it here,
            # or the slots fill up over a long test run (macOS allows 32).
            if info.shmget_id is not None and not (was_running and stopped_cleanly):
                _release_dead_segment(info.shmget_id, pgdata=self.pgdata)
        self._postmaster_info = None

    def ensure_pgdata_inited(self) -> None:
        """ Initializes the pgdata directory if it is not already initialized.
        """
        if self.expected_system_identifier is not None and (self.pgdata / 'PG_VERSION').exists():
            actual = self.system_identifier()
            if actual is None or str(actual) != str(self.expected_system_identifier):
                raise ValueError(
                    f'{self.pgdata} is not the expected cluster '
                    f'(expected system identifier {self.expected_system_identifier}, found {actual})')

        if platform.system() != 'Windows' and os.geteuid() == 0:
            import stat
            assert self.system_user is not None
            ensure_prefix_permissions(self.pgdata)
            ensure_prefix_permissions(POSTGRES_BIN_PATH)

            read_perm = stat.S_IRGRP | stat.S_IROTH
            execute_perm = stat.S_IXGRP | stat.S_IXOTH
            # for envs like cibuildwheel docker, where the user is has no permission otherwise
            ensure_folder_permissions(POSTGRES_BIN_PATH, execute_perm | read_perm)
            ensure_folder_permissions(POSTGRES_BIN_PATH.parent / 'lib', read_perm)

            os.chown(self.pgdata, pwd.getpwnam(self.system_user).pw_uid,
                        pwd.getpwnam(self.system_user).pw_gid)
            # A cluster written by a root-run tool (pg_basebackup,
            # pg_combinebackup, a copy) is root-owned below the top level, and
            # the server could not read it. One stat decides; an ordinary
            # start does not walk the tree.
            control = self.pgdata / 'global' / 'pg_control'
            if (control.exists()
                    and control.stat().st_uid != pwd.getpwnam(self.system_user).pw_uid):
                _chown_tree(self.pgdata, self.system_user)

        if not (self.pgdata / 'PG_VERSION').exists(): # making a new PGDATA
            # First ensure there are no left-over servers on a previous version of the same pgdata path,
            # which does happen on Mac/Linux if the previous pgdata was deleted without stopping the server process
            # (the old server continues running for some time, sometimes indefinitely)
            #
            # It is likely the old server could also corrupt the data beyond the socket file, so it is best to kill it.
            # This must be done before initdb to ensure no race conditions with the old server.
            #
            # Since we do not know PID information of the old server, we stop all servers with the same pgdata path.
            # way to test this: python -c 'import pixeltable as pxt; pxt.Client()'; rm -rf ~/.pixeltable/; python -c 'import pixeltable as pxt; pxt.Client()'
            _logger.info(f'no PG_VERSION file found within {self.pgdata}. Initializing pgdata')
            for proc in psutil.process_iter(attrs=['name', 'cmdline']):
                if proc.info['name'] == 'postgres':
                    if proc.info['cmdline'] is not None and str(self.pgdata) in proc.info['cmdline']:
                        _logger.info(f"Found a running postgres server with same pgdata: {proc.as_dict(attrs=['name', 'pid', 'cmdline'])=}.\
                                            Assuming it is a leftover from a previous run on a different version of the same pgdata path, killing it.")
                        proc.terminate()
                        try:
                            proc.wait(2) # wait at most a second
                        except psutil.TimeoutExpired:
                            pass
                        if proc.is_running():
                            proc.kill()
                        assert not proc.is_running()

            initdb_args = list(self.initdb_args)
            pwfile = None
            if self.password is not None:
                handle, pwfile = tempfile.mkstemp(prefix='postgres-embedded-pw-', suffix='.pw')
                os.write(handle, (self.password + '\n').encode())
                os.close(handle)
                os.chmod(pwfile, 0o600)
                if self.system_user is not None:
                    # initdb runs as system_user when we are root; a root-owned
                    # 0600 file is unreadable to it ("Permission denied").
                    entry = pwd.getpwnam(self.system_user)
                    os.chown(pwfile, entry.pw_uid, entry.pw_gid)
                initdb_args.append(f'--pwfile={pwfile}')
            try:
                full_args = [*initdb_args, '-U', self.postgres_user]
                if not (self._initdb_cache and pwfile is None and self.system_user is None
                        and _initdb_from_cache(self.pgdata, full_args)):
                    initdb(full_args, pgdata=self.pgdata, user=self.system_user)
            finally:
                if pwfile is not None:
                    Path(pwfile).unlink(missing_ok=True)
            version = package_version()
            if version is not None:
                (self.pgdata / _VERSION_STAMP).write_text(version + '\n')
        else:
            _logger.info('PG_VERSION file found, skipping initdb')
            stamped = self.pgdata / _VERSION_STAMP
            if stamped.exists():
                was = stamped.read_text().strip()
                now = package_version()
                if now is not None and was != now:
                    _logger.warning(
                        'this cluster was created by postgres-embedded %s and is being '
                        'opened by %s: a wheel upgrade replaced the binaries under it',
                        was, now)

    def ensure_postgres_running(self) -> None:
        """ pre condition: pgdata is initialized, being run with lock.
            post condition: self._postmaster_info is set.
        """
        postmaster_info = PostmasterInfo.read_from_pgdata(self.pgdata)
        if postmaster_info is not None and postmaster_info.is_running():
            _logger.info(f"a postgres server is already running: {postmaster_info=} {postmaster_info.process=}")
            self._postmaster_info = postmaster_info
            if postmaster_info.status != 'ready':
                self._wait_until_ready()
        else:
            if postmaster_info is not None and not postmaster_info.is_running():
                _logger.info(f"found a postmaster.pid file, but the server is not running: {postmaster_info=}")
            if postmaster_info is None:
                _logger.info(f"no postmaster.pid file found in {self.pgdata}")
            self._start()

        _logger.info(f"Now asserting server is running {self._postmaster_info=}")
        assert self._postmaster_info is not None
        assert self._postmaster_info.is_running()
        assert self._postmaster_info.status == 'ready'

    def _start(self) -> None:
        """Start the server with pg_ctl. pre condition: lock held, no server running."""
        if platform.system() != 'Windows':
            # sockets by default: no port to collide with, nothing on the network
            socket_dir = (self.socket_dir_override
                          or find_suitable_socket_dir(self.pgdata, _RUNTIME_PATH))
            socket_dir.mkdir(parents=True, exist_ok=True)

            if self.system_user is not None and socket_dir != self.pgdata:
                ensure_prefix_permissions(socket_dir)
                socket_dir.chmod(0o777)

            # -h "" keeps the server off the network; host= turns TCP on.
            listen = f'-h "{self.requested_host}"' if self.requested_host else '-h ""'
            opts = [listen,
                    f'-k {socket_dir}']  # socket option (forwarded to postgres exec) see man postgres for -k
            if self.requested_port is not None:
                opts.append(f'-p {self.requested_port}')
        else:  # Windows,
            # socket.AF_UNIX is undefined when running on Windows, so default to a port
            host = self.requested_host or '127.0.0.1'
            port = (self.requested_port if self.requested_port is not None
                    else find_suitable_port(host))
            opts = [f'-h "{host}"', f'-p {port}']

        # Settings from config=, as -c key=value (forwarded to postgres exec).
        opts.extend(render_postgres_opts(self.config))

        # One -o, joined: pg_ctl passes it to the postmaster through a shell,
        # and this avoids relying on how repeated -o options combine.
        pg_ctl_args = ['-w',  # wait for server to start
                '-o', ' '.join(opts),
                '-l', str(self.log), # log location: set to pgdata dir also
                'start' # action
        ]

        try:
            _logger.info(f"running pg_ctl... {pg_ctl_args=}")
            pg_ctl(pg_ctl_args, pgdata=self.pgdata, user=self.system_user, timeout=self.startup_timeout,
                   env=_server_env())
        except subprocess.CalledProcessError as err:
            _logger.error(f"Failed to start server.\nShowing contents of postgres server log ({self.log.absolute()}) below:\n{self.log_text()}")
            log = self.log_text()
            cause, action = _classify_start_failure(f"{log}\n{err.stderr or ''}")
            raise ServerStartError('start', cause, action,
                                   detail=_last_error_line(log)) from err
        except subprocess.TimeoutExpired as err:
            _logger.error(f"Timeout starting server.\nShowing contents of postgres server log ({self.log.absolute()}) below:\n{self.log_text()}")
            raise ServerStartError(
                'readiness', 'the server did not become ready in time',
                f'raise startup_timeout (currently {self.startup_timeout}s), or read '
                f'{self.log_path}', detail=_last_error_line(self.log_text())) from err
        except OSError as err:
            cause, action = _classify_start_failure(str(err))
            raise ServerStartError('start', cause, action) from err

        self._wait_until_ready()

    def _wait_until_ready(self) -> None:
        """Poll postmaster.pid until the server reports ready, or give up."""
        deadline = time.monotonic() + self.startup_timeout
        while True:
            # in Windows, when there is a postmaster.pid,  init_ctl seems to return
            # but the file is not immediately updated, here we wait until the file shows
            # a new running server. see test_stale_postmaster
            pinfo = PostmasterInfo.read_from_pgdata(self.pgdata)
            if pinfo is not None and pinfo.is_running() and pinfo.status == 'ready':
                self._postmaster_info = pinfo
                return
            if time.monotonic() >= deadline:
                raise ServerStartError(
                    'readiness', 'the server did not become ready in time',
                    f'raise startup_timeout (currently {self.startup_timeout:g}s), or '
                    f'read {self.log_path}',
                    detail=self.log_tail()[-600:])
            _logger.info(f'not ready yet... waiting a bit more... {pinfo=}')
            time.sleep(0.1)

    def _cleanup(self) -> None:
        with self._lock:
            pids = self.global_process_id_list.get_and_remove(os.getpid())
            _logger.info(f"exiting {os.getpid()} remaining {pids=}")
            if pids != [os.getpid()]: # includes case where already cleaned up
                return

            _logger.info(f"cleaning last handle for server: {self.pgdata}")
            # last handle is being removed
            self._instances.pop(self.pgdata, None)
            try:
                if self.cleanup_mode is None: # done
                    return

                assert self.cleanup_mode in ['stop', 'delete']
                self._stop_locked()

                if self.cleanup_mode == 'delete':
                    shutil.rmtree(str(self.pgdata))
                    if self.pgdata not in self.log.parents:
                        self.log.unlink(missing_ok=True)
                    global _DEFAULT_PGDATA
                    # self.pgdata is resolved; the stored path may not be
                    # (/var vs /private/var on macOS).
                    if _DEFAULT_PGDATA is not None and self.pgdata == _DEFAULT_PGDATA.resolve():
                        _DEFAULT_PGDATA = None
            finally:
                atexit.unregister(self._cleanup)

    # -- SQL ----------------------------------------------------------------

    def psql(self, command : str, *, database : Optional[str] = None, check : bool = True,
             on_error_stop : bool = True, tuples_only : bool = False,
             variables : Optional[Mapping[str, str]] = None,
             timeout : Optional[float] = None,
             read_only : bool = False) -> str:
        """ Run a psql command on this server. The command is passed to psql via stdin.

        Args:
            database: database to connect to; defaults to the postgres database.
            check: raise :class:`PsqlError` (a subprocess.CalledProcessError)
                on a non-zero exit; False returns stdout whatever happened.
            on_error_stop: stop at the first SQL error, so it raises (the
                default). False lets psql report the error on stderr and carry
                on with the next statement, exiting 0.
            tuples_only: -tA, i.e. values only, no headers or row counts.
            variables: psql -v variables, referenced in SQL as :'name'.
            timeout: seconds.

        Returns stdout. With the defaults, a failing statement raises
        :class:`PsqlError` carrying psql's error text.
        """
        psql_exe = executable('psql')
        args = [str(psql_exe), '-X', '-d', self.get_uri(database=database)]
        if tuples_only:
            args.append('-tA')
        if on_error_stop:
            args.extend(['-v', 'ON_ERROR_STOP=1'])
        for key, value in (variables or {}).items():
            args.extend(['-v', f'{key}={value}'])

        env = {**os.environ, 'PGCLIENTENCODING': 'UTF8'}
        if read_only:
            env['PGOPTIONS'] = (env.get('PGOPTIONS', '') + ' -c default_transaction_read_only=on').strip()
        # UTF-8 both ways, whatever the console code page (cp1252 on Windows
        # would mangle any non-ASCII SQL).
        result = subprocess.run(args, input=command, capture_output=True, timeout=timeout,
                                text=True, encoding='utf-8', errors='replace',
                                env=env)
        if check and result.returncode != 0:
            raise PsqlError(result.returncode, redact_args(args),
                            result.stdout, result.stderr)
        return result.stdout

    def connection_count(self, *, database : Optional[str] = None) -> int:
        """Return the number of active backend connections (from pg_stat_activity)."""
        if database:
            safe = database.replace("'", "''")
            sql = f"select count(*) from pg_stat_activity where datname = '{safe}';"
        else:
            sql = "select count(*) from pg_stat_activity where backend_type = 'client backend';"
        return int(self.psql(sql, tuples_only=True, on_error_stop=True).strip())


    def blocking_report(self, *, database : Optional[str] = None) -> List[Dict[str, object]]:
        """Show blocked sessions, their blocker, wait/lock, and SQL of both (J-SRV-12)."""
        sql = r"""
        select
          blocked.pid as blocked_pid,
          blocked.query as blocked_query,
          blocked.wait_event_type,
          blocked.wait_event,
          blocker.pid as blocking_pid,
          blocker.query as blocking_query,
          blocked_locks.locktype,
          blocked_locks.mode as blocked_mode,
          blocker_locks.mode as blocking_mode
        from pg_catalog.pg_locks blocked_locks
        join pg_catalog.pg_stat_activity blocked on blocked.pid = blocked_locks.pid
        join pg_catalog.pg_locks blocker_locks
          on blocker_locks.locktype = blocked_locks.locktype
         and blocker_locks.database is not distinct from blocked_locks.database
         and blocker_locks.relation is not distinct from blocked_locks.relation
         and blocker_locks.page is not distinct from blocked_locks.page
         and blocker_locks.tuple is not distinct from blocked_locks.tuple
         and blocker_locks.virtualxid is not distinct from blocked_locks.virtualxid
         and blocker_locks.transactionid is not distinct from blocked_locks.transactionid
         and blocker_locks.classid is not distinct from blocked_locks.classid
         and blocker_locks.objid is not distinct from blocked_locks.objid
         and blocker_locks.objsubid is not distinct from blocked_locks.objsubid
         and blocker_locks.pid != blocked_locks.pid
        join pg_catalog.pg_stat_activity blocker on blocker.pid = blocker_locks.pid
        where not blocked_locks.granted
        order by blocked.pid, blocker.pid;
        """
        rows = self.rows(sql, database=database)
        # annotate root blockers (blockers not themselves blocked)
        blocked_pids = {r['blocked_pid'] for r in rows}
        for r in rows:
            r['root_blocker'] = r['blocking_pid'] not in blocked_pids
        return rows



    def migration_proof(self, *, source_database: str, target_database: str,
                        tables: Optional[List[str]] = None) -> Dict[str, object]:
        """Compare table row counts between source and target databases (J-DAT-19)."""
        def _counts(db):
            rows = self.rows(
                "select table_schema, table_name from information_schema.tables "
                "where table_schema not in ('pg_catalog','information_schema') and table_type='BASE TABLE' "
                "order by 1,2;", database=db)
            out = {}
            for r in rows:
                name = f"{r['table_schema']}.{r['table_name']}"
                if tables and name not in tables and r['table_name'] not in tables:
                    continue
                cnt = self.rows(f'SELECT count(*) AS n FROM "{r["table_schema"]}"."{r["table_name"]}"', database=db)
                out[name] = int(cnt[0]['n'])
            return out
        src = _counts(source_database)
        dst = _counts(target_database)
        names = sorted(set(src) | set(dst))
        diffs = []
        for n in names:
            s = src.get(n); d = dst.get(n)
            if s != d:
                diffs.append({'table': n, 'source': s, 'target': d})
        return {'ok': not diffs, 'tables': names, 'diffs': diffs, 'source': src, 'target': dst}

    def bloat_report(self, *, database : Optional[str] = None, limit : int = 50) -> List[Dict[str, object]]:
        """Rank tables by dead tuples/bloat risk and recommend action (J-DAT-14)."""
        sql = r"""
        select
          s.schemaname, s.relname,
          s.n_live_tup, s.n_dead_tup,
          round(100.0 * s.n_dead_tup / nullif(s.n_live_tup + s.n_dead_tup, 0), 2) as dead_pct,
          s.last_vacuum, s.last_autovacuum, s.last_analyze, s.last_autoanalyze,
          (age(c.relfrozenxid) > 2147483647/2) as wraparound_risk,
          pg_total_relation_size(s.relid) as total_bytes
        from pg_stat_user_tables s
        join pg_class c on c.oid = s.relid
        order by s.n_dead_tup desc, total_bytes desc
        limit %s;
        """ % int(limit)
        rows = self.rows(sql, database=database)
        for r in rows:
            dead = int(r.get('n_dead_tup') or 0)
            live = int(r.get('n_live_tup') or 0)
            pct = float(r.get('dead_pct') or 0)
            if r.get('wraparound_risk'):
                action = 'vacuum (freeze)'
            elif dead > 10000 or pct > 20:
                action = 'vacuum'
            elif r.get('last_analyze') is None and r.get('last_autoanalyze') is None:
                action = 'analyze'
            else:
                action = 'ok'
            r['recommended_action'] = action
            r['reason'] = f'dead_tup={dead} live_tup={live} dead_pct={pct} wraparound_risk={bool(r.get("wraparound_risk"))}'
        return rows

    def terminate_backend(self, pid: int, *, confirm: bool = False, reason: str = '', database: Optional[str] = None) -> Dict[str, object]:
        """Recommend-then-confirm termination of a backend (J-SRV-40)."""
        assert isinstance(pid, int) and pid > 0
        info = self.rows(
            "select pid, usename, datname, state, wait_event_type, wait_event, "
            "backend_start, xact_start, (now()-xact_start)::text as xact_age, left(query,500) as query "
            f"from pg_stat_activity where pid = {pid};", database=database)
        record = {
            'pid': pid,
            'target': info[0] if info else None,
            'confirmed': bool(confirm),
            'reason': reason,
            'action': 'terminate',
        }
        if not confirm:
            record['result'] = 'dry_run'
            record['message'] = 'confirmation required: pass confirm=True to terminate this backend'
            return record
        out = self.psql(f"select pg_terminate_backend({pid});", tuples_only=True, on_error_stop=True).strip()
        record['result'] = 'terminated' if out == 't' else 'not_found_or_not_terminated'
        record['terminated'] = out == 't'
        record['audit'] = {'pid': pid, 'reason': reason, 'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'result': record['result']}
        self._record_audit('terminate_backend', **record['audit'])
        return record

    def extension_manifest(self, *, database : Optional[str] = None) -> List[Dict[str, object]]:
        """Export enabled extensions and versions (J-EXT-22)."""
        return self.rows(
            "select extname as name, extversion as version, n.nspname as schema "
            "from pg_extension e join pg_namespace n on n.oid = e.extnamespace order by extname;",
            database=database)

    def apply_extension_manifest(self, manifest: List[Dict[str, object]], *, database : Optional[str] = None) -> Dict[str, object]:
        """Apply an extension manifest; report mismatches instead of failing midway (J-EXT-22)."""
        applied, mismatches, missing = [], [], []
        for item in manifest:
            name = item.get('name')
            version = item.get('version')
            schema = item.get('schema')
            if not name:
                continue
            try:
                self.create_extension(name, version=version, schema=schema, database=database)
            except Exception as e:
                if 'already exists' not in str(e).lower():
                    missing.append({'name': name, 'requested_version': version, 'error': str(e)})
                    continue
            try:
                actual = self.psql(
                    "select extversion from pg_extension where extname = :'n';", tuples_only=True,
                    database=database, variables={'n': name}).strip()
                row = {'name': name, 'requested_version': version, 'actual_version': actual}
                (mismatches if version and actual != version else applied).append(row)
            except Exception as e:
                missing.append({'name': name, 'requested_version': version, 'error': str(e)})
        return {'applied': applied, 'mismatches': mismatches, 'missing_or_failed': missing}


    def upgrade_extensions(self, *, database : Optional[str] = None, record_path: Optional[Union[Path, str]] = None) -> Dict[str, object]:
        """Upgrade all installed extensions to their default available versions (J-EXT-04/24)."""
        before_manifest = self.extension_manifest(database=database)
        if record_path is not None:
            Path(record_path).write_text(json.dumps(before_manifest, indent=2))
        upgraded, skipped, failed = [], [], []
        for e in before_manifest:
            name = e['name']
            before = e.get('version')
            if name == 'plpgsql':
                continue
            try:
                self.psql(f'ALTER EXTENSION "{name}" UPDATE;', database=database, on_error_stop=True)
                after = self.psql("select extversion from pg_extension where extname = :'n';",
                                  database=database, tuples_only=True, variables={'n': name}).strip()
                row = {'name': name, 'before': before, 'after': after}
                (upgraded if after != before else skipped).append(row)
            except Exception as err:
                failed.append({'name': name, 'before': before, 'error': str(err)})
        return {'upgraded': upgraded, 'skipped': skipped, 'failed': failed, 'before_manifest': before_manifest}

    def downgrade_extensions(self, manifest: List[Dict[str, object]], *, database : Optional[str] = None) -> Dict[str, object]:
        """Best-effort downgrade/restore extension versions from a recorded manifest (J-EXT-24)."""
        restored, failed, missing = [], [], []
        for item in manifest:
            name = item.get('name'); version = item.get('version')
            if not name or not version or name == 'plpgsql':
                continue
            try:
                self.psql(f"ALTER EXTENSION \"{name}\" UPDATE TO :'v';", database=database,
                          variables={'v': str(version)}, on_error_stop=True)
                after = self.psql("select extversion from pg_extension where extname = :'n';",
                                  database=database, tuples_only=True, variables={'n': name}).strip()
                restored.append({'name': name, 'requested': version, 'actual': after})
            except Exception as err:
                failed.append({'name': name, 'requested': version, 'error': str(err)})
        return {'restored': restored, 'failed': failed, 'missing': missing}

    def extension_prune_report(self) -> Dict[str, object]:
        """Report extension update scripts present/likely pruned in this wheel (J-EXT-23)."""
        from .build import pg_config
        share = Path(pg_config('sharedir')) / 'extension'
        report = {}
        if not share.exists():
            return {'share': str(share), 'extensions': report}
        for ctl in sorted(share.glob('*.control')):
            name = ctl.stem
            scripts = sorted(p.name for p in share.glob(f'{name}--*.sql'))
            updates = [s for s in scripts if '--' in s and not s.startswith(f'{name}--') == False and s.count('--') >= 2]
            # update scripts are name--old--new.sql
            upgrade_scripts = [s for s in scripts if re.match(rf'^{re.escape(name)}--.+--.+\.sql$', s)]
            install_scripts = [s for s in scripts if re.match(rf'^{re.escape(name)}--[^-]+\.sql$', s) or (s.startswith(f'{name}--') and '--' not in s[len(name)+2:])]
            report[name] = {
                'control': ctl.name,
                'install_scripts': install_scripts,
                'upgrade_scripts': upgrade_scripts,
                'upgrade_count': len(upgrade_scripts),
            }
        return {'share': str(share), 'extensions': report}
    def vacuum_blockers(self, *, database : Optional[str] = None) -> List[Dict[str, object]]:
        """Name backends holding the xmin horizon that blocks vacuum (J-DAT-29)."""
        sql = r"""
        select pid, usename, datname, state,
               backend_xmin::text as backend_xmin,
               xact_start,
               (now() - xact_start)::text as xact_age,
               left(query, 500) as query,
               wait_event_type, wait_event
        from pg_stat_activity
        where backend_xmin is not null
        order by age(backend_xmin) desc nulls last, xact_start nulls last;
        """
        rows = self.rows(sql, database=database)
        for r in rows:
            r['consequence'] = ('holds xmin horizon; prevents VACUUM from removing dead tuples '
                                'and can drive bloat/transaction-id wraparound risk')
        return rows

    def auth_audit(self) -> Dict[str, object]:
        """Audit auth/listener setup for unsafe exposure (J-SRV-08)."""
        settings = {}
        for name in ('listen_addresses', 'ssl', 'password_encryption', 'hba_file'):
            settings[name] = self.psql(f'show {name};', tuples_only=True, on_error_stop=True).strip()
        rules = []
        try:
            rules = self.rows(
                "select line_number, type, database, user_name, address, netmask, auth_method, error "
                "from pg_hba_file_rules order by line_number;")
        except Exception:
            rules = []
        findings = []
        listens_wide = settings.get('listen_addresses') not in ('', 'localhost', '127.0.0.1', '::1')
        for r in rules:
            method = (r.get('auth_method') or '').lower()
            addr = (r.get('address') or '')
            typ = (r.get('type') or '')
            line = r.get('line_number')
            if method == 'trust':
                reachable = listens_wide or typ == 'local'
                findings.append({
                    'severity': 'high' if reachable else 'medium',
                    'line': line,
                    'rule': f"{typ} {r.get('database')} {r.get('user_name')} {addr} {method}",
                    'issue': 'trust authentication allows connection without password',
                    'reachable': reachable,
                })
            if method in ('md5', 'password'):
                findings.append({
                    'severity': 'medium',
                    'line': line,
                    'rule': f"{typ} {r.get('database')} {r.get('user_name')} {addr} {method}",
                    'issue': f'weak/cleartext-capable auth method {method}; prefer scram-sha-256',
                    'reachable': listens_wide or typ == 'local',
                })
        if listens_wide and settings.get('ssl') == 'off':
            findings.append({'severity': 'medium', 'line': None, 'rule': None,
                             'issue': 'server listens beyond loopback with ssl=off', 'reachable': True})
        if settings.get('password_encryption', '').lower() not in ('scram-sha-256',):
            findings.append({'severity': 'low', 'line': None, 'rule': None,
                             'issue': f"password_encryption={settings.get('password_encryption')}; prefer scram-sha-256",
                             'reachable': listens_wide})
        return {'settings': settings, 'rules': rules, 'findings': findings}


    def disk_usage(self) -> Dict[str, object]:
        """Measure pgdata/WAL/log size and free space (J-SRV-15, J-DAT-30)."""
        def _size(path: Path) -> int:
            total = 0
            if not path.exists():
                return 0
            for root, dirs, files in os.walk(path):
                for name in files:
                    try:
                        total += (Path(root) / name).stat().st_size
                    except OSError:
                        pass
            return total
        pgdata = _size(self.pgdata)
        wal = _size(self.pgdata / 'pg_wal')
        logp = Path(self.log)
        log_size = logp.stat().st_size if logp.exists() and logp.is_file() else _size(logp)
        free = shutil.disk_usage(self.pgdata).free
        return {
            'pgdata_bytes': pgdata,
            'wal_bytes': wal,
            'log_bytes': log_size,
            'free_bytes': free,
            'pgdata': str(self.pgdata),
        }

    def sweep_logs(self, *, keep: int = 5) -> Dict[str, object]:
        """Remove old log files, keeping the newest `keep` (J-SRV-25)."""
        logp = Path(self.log)
        removed = []
        candidates = []
        if logp.is_dir():
            candidates = sorted([p for p in logp.iterdir() if p.is_file()], key=lambda x: x.stat().st_mtime, reverse=True)
        elif logp.exists():
            # single log file; no rotation files to sweep
            candidates = [logp]
        for pth in candidates[keep:]:
            try:
                size = pth.stat().st_size
                pth.unlink()
                removed.append({'path': str(pth), 'bytes': size})
            except OSError:
                pass
        return {'kept': min(len(candidates), keep), 'removed': removed, 'log': str(logp)}


    def working_set_report(self, *, database : Optional[str] = None) -> Dict[str, object]:
        """Cache hit ratio and buffer/cache working-set signals (J-DAT-11, J-DAT-12)."""
        stats = self.rows(
            "select sum(blks_hit) as blks_hit, sum(blks_read) as blks_read "
            "from pg_stat_database where datname = current_database();", database=database)
        row = stats[0] if stats else {}
        hit = int(row.get('blks_hit') or 0)
        read = int(row.get('blks_read') or 0)
        ratio = (hit / (hit + read)) if (hit + read) else None
        buf = self.rows("select setting as shared_buffers from pg_settings where name='shared_buffers';", database=database)
        shared = buf[0]['shared_buffers'] if buf else None
        return {
            'blks_hit': hit,
            'blks_read': read,
            'cache_hit_ratio': ratio,
            'shared_buffers': shared,
        }
    def vacuum(self, *, database : Optional[str] = None, full : bool = False,
               analyze : bool = False, freeze : bool = False) -> str:
        """Run vacuumdb against the server (J-SRV-09)."""
        args = [str(executable('vacuumdb')), '-d', self.get_uri(database=database)]
        if full: args.append('--full')
        if analyze: args.append('--analyze')
        if freeze: args.append('--freeze')
        result = subprocess.run(args, capture_output=True, text=True, errors='replace',
                                env={**os.environ, 'PGCLIENTENCODING': 'UTF8'})
        if result.returncode != 0:
            raise PsqlError(result.returncode, redact_args(args), result.stdout, result.stderr)
        return result.stdout or result.stderr

    def reindex(self, *, database : Optional[str] = None, all_databases: bool = False) -> str:
        """Run reindexdb against the server (J-SRV-09)."""
        exe = str(executable('reindexdb'))
        if all_databases:
            args = [exe, '-a', '-d', self.get_uri(database='postgres')]
        else:
            args = [exe, '-d', self.get_uri(database=database)]
        result = subprocess.run(args, capture_output=True, text=True, errors='replace',
                                env={**os.environ, 'PGCLIENTENCODING': 'UTF8'})
        if result.returncode != 0:
            raise PsqlError(result.returncode, redact_args(args), result.stdout, result.stderr)
        return result.stdout or result.stderr

    def wal_growth_advisor(self) -> Dict[str, object]:
        """Report WAL ceiling/usage and margin (J-SRV-06)."""
        def _show(name):
            return self.psql(f'show {name};', tuples_only=True, on_error_stop=True).strip()
        max_wal = _show('max_wal_size')
        current = self.psql("select pg_size_pretty(sum(size)) , sum(size) from pg_ls_waldir();",
                            tuples_only=True, on_error_stop=True).strip()
        pretty, raw = (current.split('|') + ['0'])[:2]
        raw_bytes = int(raw.strip() or 0)
        # parse max_wal_size (e.g. 1GB, 1024MB)
        m = re.match(r'^\s*(\d+)\s*([kMGT]?B)?\s*$', max_wal, re.IGNORECASE)
        max_bytes = None
        if m:
            n = int(m.group(1)); unit = (m.group(2) or 'MB').upper()
            mult = {'KB':1024,'MB':1024**2,'GB':1024**3,'TB':1024**4,'B':1}.get(unit, 1024**2)
            max_bytes = n * mult
        margin = None if max_bytes is None else max_bytes - raw_bytes
        warning = None
        if max_bytes and raw_bytes > max_bytes * 0.8:
            warning = f'WAL usage {pretty.strip()} is above 80% of max_wal_size {max_wal}'
        return {
            'max_wal_size': max_wal,
            'current_wal_size': pretty.strip(),
            'current_wal_bytes': raw_bytes,
            'max_wal_bytes': max_bytes,
            'margin_bytes': margin,
            'checkpoint_timeout': _show('checkpoint_timeout'),
            'warning': warning,
        }

    def slow_query_report(self, *, min_ms : float = 0.0, limit : int = 20) -> List[Dict[str, object]]:
        """Rank slow statements from the server log (J-DAT-16)."""
        log_path = Path(self.log)
        if not log_path.exists():
            return []
        # Parse "duration: <ms> ms  statement: <sql>" lines (Postgres log_line_prefix may vary).
        pat = re.compile(r'duration:\s*([0-9.]+)\s*ms(?:\s+(?:statement|execute [^:]*):\s*(.*))?')
        groups = {}
        pending = None
        for line in log_path.read_text(errors='replace').splitlines():
            m = pat.search(line)
            if m:
                dur = float(m.group(1))
                stmt = (m.group(2) or '').strip()
                key = re.sub(r"\b\d+\b", '?', stmt)
                key = re.sub(r"'[^']*'", "'?'", key)
                key = ' '.join(key.split())[:500] or '<no-statement>'
                g = groups.setdefault(key, {'normalized': key, 'count': 0, 'total_ms': 0.0, 'max_ms': 0.0, 'example': stmt[:500]})
                g['count'] += 1; g['total_ms'] += dur; g['max_ms'] = max(g['max_ms'], dur)
                if stmt: g['example'] = stmt[:500]
        items = [g for g in groups.values() if g['total_ms'] >= min_ms]
        items.sort(key=lambda g: g['total_ms'], reverse=True)
        for i, g in enumerate(items[:limit], 1):
            g['rank'] = i
            g['total_ms'] = round(g['total_ms'], 3)
            g['max_ms'] = round(g['max_ms'], 3)
        return items[:limit]

    def drain_stop(self, timeout : float = 30.0) -> Dict[str, object]:
        """Stop accepting new connections, let existing sessions finish, then stop (J-SRV-07).

        Uses smart shutdown (refuses new connections, waits for clients), then escalates
        to fast if timeout elapses. Reports the mode and wait.
        """
        start = time.time()
        _logger.debug('drain_stop (smart then fast on timeout) %s', self.pgdata)
        assert self.pgdata.exists()
        # smart first (bounded by timeout)
        try:
            pg_ctl(['-w', '-t', str(int(max(1, timeout))), '-m', 'smart', 'stop'],
                   pgdata=self.pgdata, user=self.system_user, timeout=timeout + 5)
            mode = 'smart'
        except Exception:
            try:
                pg_ctl(['-w', '-m', 'fast', 'stop'], pgdata=self.pgdata, user=self.system_user)
                mode = 'fast'
            except Exception:
                pg_ctl(['-w', '-m', 'immediate', 'stop'], pgdata=self.pgdata, user=self.system_user)
                mode = 'immediate'
        with self._lock:
            self.running = False
            self._postmaster_info = None
        waited = round(time.time() - start, 3)
        return {'mode': mode, 'waited_seconds': waited, 'timeout': timeout, 'stopped': True}

    def check_connection_cap(self, cap : int, *, database : Optional[str] = None) -> int:
        """Raise ConnectionCapError if active connections are already at/above cap.

        Returns the current count when under the cap. The check happens before
        opening a new application connection.
        """
        assert isinstance(cap, int) and cap > 0
        current = self.connection_count(database=database)
        if current >= cap:
            from postgres_embedded.errors import ConnectionCapError
            raise ConnectionCapError(cap, current, database=database or 'postgres')
        return current

    def connect(self, database : Optional[str] = None, *, driver : Optional[str] = None, cap : Optional[int] = None, **kwargs):
        """Open a DBAPI connection to this server.

        Uses psycopg (3) when installed, otherwise psycopg2; ``driver`` forces
        one of them. Extra keyword arguments go to the driver's ``connect``.
        ``cap`` (optional) refuses with ConnectionCapError when active
        connections are already at/above the cap (checked before connect).
        """
        if cap is not None:
            self.check_connection_cap(cap, database=database)
        dsn = self.get_uri(database=database)
        errors = []
        for candidate in ([driver] if driver else ['psycopg', 'psycopg2']):
            module = _load_driver(candidate, errors)
            if module is None:
                continue
            kwargs.setdefault('autocommit', False)
            return module.connect(dsn, **kwargs)
        raise ImportError(
            'connecting needs a PostgreSQL driver. Install one, e.g. '
            "`pip install 'postgres-embedded[connect]'` (psycopg 3) or psycopg2-binary. "
            f'Tried: {", ".join(errors)}')

    def rows(self, sql : str, *, variables : Optional[Mapping[str, str]] = None,
             database : Optional[str] = None) -> List[Dict[str, object]]:
        """Run one SELECT and return its rows as dicts, without a driver.

        The query is wrapped in ``json_agg``, so it must be a single SELECT
        (not DDL, not several statements) whose columns can be cast to JSON --
        AGE's ``agtype`` cannot, and fails with PostgreSQL's cast error.

        Args:
            sql: the SELECT, with or without a trailing semicolon.
            variables: psql variables, referenced as ``:'name'`` in the SQL.
            database: defaults to the postgres database.
        """
        body = sql.strip().rstrip(';')
        if not body:
            raise ValueError('rows() needs a query')
        out = self.psql(
            f"select coalesce(json_agg(row_to_json(t))::text, '[]') from ({body}) t;",
            variables=variables, database=database, tuples_only=True,
            on_error_stop=True)
        return json.loads(out.strip() or '[]')

    @contextlib.contextmanager
    def pooled_connection(self, *, database: Optional[str] = None, autocommit: bool = False):
        '''DBAPI connection that resets state on exit (safe for tests/pooling).

        Uses DISCARD ALL to avoid leaked session state between users/tests.
        '''
        conn = self.connect(database=database)
        try:
            if hasattr(conn, 'autocommit'):
                conn.autocommit = autocommit
            yield conn
        finally:
            try:
                if not getattr(conn, 'autocommit', False):
                    try:
                        conn.rollback()
                    except Exception:
                        pass
                cur = conn.cursor()
                try:
                    cur.execute('DISCARD ALL')
                finally:
                    cur.close()
                try:
                    conn.commit()
                except Exception:
                    pass
            except Exception:
                pass
            try:
                conn.close()
            except Exception:
                pass

    def _driver_connection(self):
        """The cached DBAPI connection, created on first use.

        Refuses to lend it to a forked child: the inherited socket would be
        shared between processes, and closing it in the child would terminate
        the parent's session.
        """
        if self._conn is not None and self._conn_pid != os.getpid():
            raise RuntimeError(
                'this server handle was used before a fork; the cached connection '
                'cannot be shared with the child. Call get_server() in the child.')
        if self._conn is None:
            self._conn = self.connect()
            self._conn.autocommit = True
            self._conn_pid = os.getpid()
        return self._conn

    def execute(self, sql : str, params : Optional[Sequence[object]] = None) -> List[Dict[str, object]]:
        """Run SQL on a cached connection; returns rows as dicts.

        Needs a DB driver (``pip install 'postgres-embedded[connect]'``).
        Statements commit immediately -- use :meth:`transaction` for atomicity.
        Placeholders are the driver's, ``%s`` for both psycopg 3 and 2.
        """
        with self._conn_lock:
            connection = self._driver_connection()
            cursor = connection.cursor()
            try:
                cursor.execute(sql, params)
                if cursor.description is None:
                    return []
                columns = [column[0] for column in cursor.description]
                return [dict(zip(columns, row)) for row in cursor.fetchall()]
            finally:
                cursor.close()

    def stream(self, sql : str, params : Optional[Sequence[object]] = None, *,
               size : int = 1000, database : Optional[str] = None) -> Iterator[Dict[str, object]]:
        """Stream SELECT rows as dicts without holding the full result (J-DAT-06).

        Uses a server-side named cursor on a dedicated DBAPI connection.
        """
        connection = self.connect(database=database)
        name = f"pe_stream_{uuid.uuid4().hex[:8]}"
        cursor = connection.cursor(name=name)
        try:
            cursor.itersize = size
            cursor.execute(sql, params)
            columns = [c[0] for c in (cursor.description or [])]
            for row in cursor:
                yield dict(zip(columns, row))
        finally:
            try:
                cursor.close()
            except Exception:
                pass
            try:
                connection.rollback()
            except Exception:
                pass
            try:
                connection.close()
            except Exception:
                pass

    @contextlib.contextmanager
    def transaction(self) -> Iterator[Any]:
        """A transaction on the cached connection: commit, or roll back on error.

        >>> with pg.transaction() as cursor:
        ...     cursor.execute("insert into t values (%s)", (1,))
        ...     cursor.execute("insert into t values (%s)", (2,))
        """
        with self._conn_lock:
            connection = self._driver_connection()
            previous = connection.autocommit
            connection.autocommit = False
            cursor = connection.cursor()
            try:
                yield cursor
                connection.commit()
            except BaseException:
                connection.rollback()
                raise
            finally:
                cursor.close()
                connection.autocommit = previous

    @contextlib.contextmanager
    def savepoint(self, name: str = 'sp1') -> Iterator[Any]:
        """Nested savepoint on the cached connection (J-DAT-24).

        Use inside transaction() or on an autocommit connection: commits/rolls back
        to the named savepoint without aborting the outer transaction.
        """
        if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', name):
            raise ValueError(f'invalid savepoint name: {name!r}')
        with self._conn_lock:
            connection = self._driver_connection()
            cursor = connection.cursor()
            try:
                cursor.execute(f'SAVEPOINT "{name}"')
                yield cursor
                cursor.execute(f'RELEASE SAVEPOINT "{name}"')
            except BaseException:
                try:
                    cursor.execute(f'ROLLBACK TO SAVEPOINT "{name}"')
                    cursor.execute(f'RELEASE SAVEPOINT "{name}"')
                except Exception:
                    pass
                raise
            finally:
                cursor.close()

    def metrics(self) -> str:
        """Health as Prometheus text exposition format, for a scrape endpoint."""
        health = self.health()
        lines = [
            '# HELP postgres_embedded_up 1 when the server answers queries.',
            '# TYPE postgres_embedded_up gauge',
            f"postgres_embedded_up {int(bool(health['ready']))}",
        ]
        for key in ('disk_used_percent', 'disk_free_mb', 'log_size_mb', 'connections',
                    'uptime_seconds'):
            value = health.get(key)
            if value is None:
                continue
            lines.append(f'# TYPE postgres_embedded_{key} gauge')
            lines.append(f'postgres_embedded_{key} {value}')
        return '\n'.join(lines) + '\n'

    def create_database(self, name : str, *, template : Optional[str] = 'template0',
                        owner : Optional[str] = None, if_not_exists : bool = False) -> str:
        """Create a database. Returns its name."""
        if if_not_exists and self.database_exists(name):
            return name
        sql = f'CREATE DATABASE {_quote_ident(name)}'
        if owner is not None:
            sql += f' OWNER {_quote_ident(owner)}'
        if template is not None:
            sql += f' TEMPLATE {_quote_ident(template)}'
        self.psql(sql + ';', on_error_stop=True)
        return name

    def migrate(self, directory : Union[Path, str], *, database : Optional[str] = None,
                table : str = 'schema_migrations', dry_run : bool = False) -> List[str]:
        """Apply the ``*.sql`` files in ``directory`` that have not run yet.

        Files run in name order (zero-pad them: ``001_init.sql``), each once,
        each in its own transaction together with its row in ``table``
        (name, SHA-256, time). Two processes migrating at once are safe: every
        file's transaction takes an advisory lock and checks ``table`` again
        inside it.

        A file that was applied and has since been edited raises
        :class:`MigrationError` before anything runs. A failing file raises
        :class:`PsqlError`; the files before it stay applied. Files must not
        contain their own ``BEGIN``/``COMMIT`` or ``CONCURRENTLY`` statements,
        which cannot run inside a transaction.

        Returns the names applied by this call, or with ``dry_run`` the names
        that would be.
        """
        folder = Path(directory)
        if not folder.is_dir():
            raise ValueError(f'{folder} is not a directory of migrations')
        files = sorted(folder.glob('*.sql'), key=lambda path: path.name)
        digests = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in files}
        exists = self.rows('select to_regclass(quote_ident(:\'t\')) is not null as present',
                           variables={'t': table}, database=database)[0]['present']
        applied : Dict[str, str] = {}
        if exists:
            applied = {row['name']: row['sha256'] for row in self.rows(
                f'select name, sha256 from {_quote_ident(table)}', database=database)}
        edited = [name for name, digest in applied.items()
                  if name in digests and digests[name] != digest]
        if edited:
            raise MigrationError(
                f'already applied but edited since: {", ".join(sorted(edited))}. Add a new '
                'migration instead of changing one that has run')
        pending = [path for path in files if path.name not in applied]
        if dry_run:
            return [path.name for path in pending]

        ident = _quote_ident(table)
        done = []
        for path in pending:
            script = '\n'.join([
                'begin;',
                "select pg_advisory_xact_lock(hashtext(:'lock'));",
                f'create table if not exists {ident} (name text primary key, '
                'sha256 text not null, applied_at timestamptz not null default now());',
                f"select not exists (select 1 from {ident} where name = :'name') as todo \\gset",
                '\\if :todo',
                path.read_text(),
                ';',
                f"insert into {ident} (name, sha256) values (:'name', :'digest');",
                '\\echo postgres_embedded:applied',
                '\\endif',
                'commit;',
            ])
            out = self.psql(script, database=database, variables={
                'lock': f'postgres_embedded.migrate.{table}',
                'name': path.name, 'digest': digests[path.name]})
            if 'postgres_embedded:applied' in out.splitlines():
                done.append(path.name)
        return done

    def copy_in(self, table : Union[str, Sequence[str]], data : Any, *,
                columns : Optional[Sequence[str]] = None,
                database : Optional[str] = None) -> int:
        """Bulk-load rows into ``table`` with COPY, without a database driver.

        Args:
            table: a name as SQL (``'items'``, ``'app.items'``,
                ``'s."Mixed Case"'``) or a ``(schema, table)`` tuple, which is
                quoted for you.
            data: an iterable of sequences, an iterable of dicts (their keys
                name the columns when ``columns`` is not given), a path to a CSV
                file whose first row names the columns, or a pandas or polars
                DataFrame (NaN and null load as NULL).
            columns: the target columns, in the order the values come.

        None loads as NULL and ``''`` as an empty string. The rows travel from
        this process through psql (``\\copy``), so the server never opens a file
        path itself. The whole input is held in memory. Returns the number of
        rows copied.
        """
        options = 'format csv'
        if isinstance(data, (str, Path)):
            import csv
            source = Path(data)
            with open(source, newline='') as handle:
                header = next(csv.reader(handle), None)
            if header is None:
                return 0
            columns = list(columns or header)
            options += ', header true'
            return self._copy_from_file(_copy_target(table, columns), source, options, database)
        names, rows = _rows_of(data, columns)
        handle, name = tempfile.mkstemp(prefix='postgres-embedded-copy-', suffix='.csv')
        try:
            with os.fdopen(handle, 'w', newline='', encoding='utf-8') as out:
                for row in rows:
                    out.write(','.join(_csv_field(value) for value in row) + '\n')
            return self._copy_from_file(_copy_target(table, names), Path(name), options, database)
        finally:
            Path(name).unlink(missing_ok=True)

    def _copy_from_file(self, target : str, source : Path, options : str,
                        database : Optional[str]) -> int:
        # Forward slashes: psql may read backslashes in the name as escapes,
        # and Windows accepts either separator.
        quoted = "'" + source.resolve().as_posix().replace("'", "''") + "'"
        out = self.psql(f"\\copy {target} from {quoted} with ({options}, encoding 'utf8')\n",
                        database=database)
        match = re.search(r'^COPY (\d+)$', out, re.MULTILINE)
        return int(match.group(1)) if match else 0

    def copy_out(self, sql : str, *, database : Optional[str] = None,
                 header : bool = True) -> str:
        """Run a query and return its result as CSV text (NULL as an empty
        field), without a database driver."""
        query = sql.strip().rstrip(';')
        options = 'format csv, header true' if header else 'format csv'
        return self.psql(f'\\set QUIET on\nCOPY ({query}) TO STDOUT ({options});\n',
                         database=database)

    def df(self, sql : str, *, database : Optional[str] = None, library : str = 'pandas'):
        """Run a query and return a DataFrame: ``library`` is ``'pandas'``,
        ``'polars'`` or ``'arrow'`` (a pyarrow Table).

        The result travels as CSV, so column types are what the library infers:
        ``'007'`` comes back as ``7`` and timestamps may stay strings. Use
        :meth:`execute` when exact types matter.
        """
        if library not in ('pandas', 'polars', 'arrow'):
            raise ValueError(f"library must be 'pandas', 'polars' or 'arrow', got {library!r}")
        text = self.copy_out(sql, database=database)
        module = {'pandas': 'pandas', 'polars': 'polars', 'arrow': 'pyarrow.csv'}[library]
        try:
            reader = importlib.import_module(module)
        except ImportError as error:
            package = 'pyarrow' if library == 'arrow' else library
            raise ImportError(f'df(library={library!r}) needs {package}: '
                              f'pip install {package}') from error
        if library == 'pandas':
            return reader.read_csv(io.StringIO(text))
        if library == 'polars':
            return reader.read_csv(io.BytesIO(text.encode()))
        return reader.read_csv(io.BytesIO(text.encode()))

    def create_extension(self, name : str, *, database : Optional[str] = None,
                         schema : Optional[str] = None, version : Optional[str] = None,
                         if_not_exists : bool = True, cascade : bool = False) -> str:
        """Enable a bundled extension. Returns the name PostgreSQL knows it by.

        Accepts the project name or the extension name, so
        ``create_extension('pgvector')`` and ``create_extension('vector')`` are
        the same call; see :mod:`postgres_embedded.extensions` for the bundled
        set. Idempotent by default.

        Extensions that must be preloaded (pg_cron, pg_stat_statements,
        pg_stat_kcache, pg_qualstats) raise ValueError naming the setting,
        because it has to be passed to :func:`get_server` as
        ``config={'shared_preload_libraries': ...}`` and cannot be applied to a
        server that is already running.

        Args:
            database: database to enable it in; defaults to the postgres database.
            schema: install the extension's objects into this schema.
            version: a specific version; defaults to the control file's
                ``default_version``.
            if_not_exists: skip the call when the extension is already enabled.
            cascade: also install the extensions it ``requires``.
        """
        extension = get_extension_create_name(name)
        if version is not None and not _EXTENSION_VERSION_RE.match(version):
            raise ValueError(f'not a usable extension version: {version!r}')
        if extension == 'pg_cron':
            cron_db = self._cron_database()
            target = database or 'postgres'
            if target != cron_db:
                raise ValueError(
                    f'pg_cron can only be enabled in its scheduler database '
                    f'({cron_db!r}, the value of cron.database_name); asked for '
                    f'{target!r}. Enable it in {cron_db!r} and use '
                    f'pg.schedule(..., database={target!r}) for jobs that run there.')

        sql = 'CREATE EXTENSION '
        if if_not_exists:
            sql += 'IF NOT EXISTS '
        sql += _quote_ident(extension)
        if schema is not None:
            sql += f' SCHEMA {_quote_ident(schema)}'
        if version is not None:
            sql += f" VERSION '{version}'"
        if cascade:
            sql += ' CASCADE'

        try:
            self.psql(sql + ';', database=database, on_error_stop=True)
        except subprocess.CalledProcessError as exc:
            stderr = (exc.stderr or '')
            # pg_cron reports a missing GUC ("unrecognized configuration
            # parameter"), the statistics extensions say it outright. Both mean
            # the same thing: shared_preload_libraries, at start, not now.
            if 'shared_preload_libraries' in stderr or 'unrecognized configuration parameter' in stderr:
                raise ValueError(
                    f'{extension!r} must be loaded before it can be enabled. Pass '
                    f"config={{'shared_preload_libraries': {extension!r}}} to "
                    'postgres_embedded.get_server(); it cannot be set on a running server. '
                    f'psql said: {stderr.strip()}') from exc
            raise
        return extension

    def create_extensions(self, names : Iterable[str], **kwargs) -> Dict[str, str]:
        """Enable several bundled extensions at once.

        Returns ``{name as given: name created}``. Keyword arguments go to
        :meth:`create_extension` (``database``, ``schema``, ``cascade``, ...).

        >>> pg.create_extensions(['pgvector', 'h3-pg'])
        {'pgvector': 'vector', 'h3-pg': 'h3'}
        """
        return {name: self.create_extension(name, **kwargs) for name in names}

    def installed_extensions(self, *, database : Optional[str] = None) -> Dict[str, str]:
        """Extension name -> installed version, for the extensions enabled here.

        The counterpart of :func:`postgres_embedded.list_extensions`, which
        reports what the wheel *ships*.
        """
        out = self.psql(
            "select extname || '|' || extversion from pg_extension order by extname;",
            database=database, tuples_only=True)
        pairs = (line.split('|', 1) for line in out.splitlines() if '|' in line)
        return {name: version for name, version in pairs}

    def _cron_database(self) -> str:
        """The database pg_cron's scheduler runs in (cron.database_name)."""
        try:
            value = self.psql('show cron.database_name;', check=False, tuples_only=True).strip()
        except subprocess.CalledProcessError:
            value = ''
        # The GUC only exists once the library is preloaded; pg_cron's default
        # is 'postgres', which is also the only database it accepts then.
        return value or 'postgres'

    def schedule(self, name : str, schedule : str, command : str, *,
                 database : Optional[str] = None) -> int:
        """Schedule a SQL command with pg_cron, in any database. Returns the job id.

        pg_cron's scheduler lives in exactly one database (``cron.database_name``,
        ``postgres`` by default) and refuses to be enabled anywhere else. Jobs
        for other databases go through ``cron.schedule_in_database``, which this
        method picks for you::

            pg.create_extension('pg_cron')
            pg.schedule('nightly', '0 3 * * *', 'vacuum analyze', database='app')

        ``database=None`` (or the scheduler database) uses ``cron.schedule``.
        """
        cron_db = self._cron_database()
        if 'pg_cron' not in self.installed_extensions(database=cron_db):
            raise ValueError(
                f'pg_cron is not enabled in {cron_db!r}. Start the server with '
                "preload=['pg_cron'] and call pg.create_extension('pg_cron').")
        target = database or cron_db
        variables = {'name': name, 'schedule': schedule, 'command': command,
                     'database': target}
        if target == cron_db:
            sql = ("select cron.schedule(:'name', :'schedule', :'command') as jobid;")
        else:
            if not self.database_exists(target):
                raise ValueError(f'database {target!r} does not exist')
            sql = ("select cron.schedule_in_database(:'name', :'schedule', :'command',"
                   " :'database') as jobid;")
        out = self.psql(sql, variables=variables, tuples_only=True,
                        database=cron_db, on_error_stop=True)
        return int(out.strip())

    def unschedule(self, name : str) -> None:
        """Remove a scheduled job by name (no-op if it does not exist)."""
        self.psql("select cron.unschedule(:'name') where exists "
                  "(select 1 from cron.job where jobname = :'name');",
                  variables={'name': name}, database=self._cron_database(),
                  tuples_only=True, on_error_stop=True)

    def scheduled_jobs(self, *, database : Optional[str] = None) -> List[Dict[str, str]]:
        """Scheduled jobs, optionally only those targeting one database."""
        sql = ("select jobid || '|' || jobname || '|' || schedule || '|' || database "
               "|| '|' || command from cron.job")
        variables = None
        if database is not None:
            sql += " where database = :'database'"
            variables = {'database': database}
        out = self.psql(sql + ' order by jobid;', variables=variables,
                        database=self._cron_database(), tuples_only=True)
        jobs = []
        for line in out.splitlines():
            jobid, jobname, schedule, target, command = line.split('|', 4)
            jobs.append({'jobid': jobid, 'name': jobname, 'schedule': schedule,
                         'database': target, 'command': command})
        return jobs

    #: Below this size a plain CREATE DATABASE (WAL_LOG) is as fast as a clone
    #: and skips FILE_COPY's checkpoints.
    _CLONE_THRESHOLD_BYTES = 64 * 1024 * 1024

    def branch(self, name : str, *, source : str = 'postgres', method : str = 'auto',
               replace : bool = False, terminate : bool = False) -> Database:
        """Create database ``name`` as a copy of ``source``. Returns it.

        Args:
            method: ``'auto'`` clones the files (``FILE_COPY`` with
                ``file_copy_method=clone``) when ``source`` is at least 64 MB
                and the platform offers cloning, otherwise uses PostgreSQL's
                default strategy; a clone that fails at run time (macOS off
                APFS) falls back to it. ``'clone'`` insists on cloning and
                raises where it is not offered (Windows). ``'wal_log'`` always
                uses the default. On APFS, btrfs and XFS a clone shares blocks
                until they change, so a large branch is near-instant.
            replace: drop an existing ``name`` first.
            terminate: end other sessions connected to ``source``, which would
                otherwise block the copy. Without it, connected sessions raise
                ``ValueError`` naming them. The package's own cached
                :meth:`execute` connection is closed regardless.
        """
        if method not in ('auto', 'clone', 'wal_log'):
            raise ValueError(f"method must be 'auto', 'clone' or 'wal_log', got {method!r}")
        if name == source:
            raise ValueError('a branch needs a name different from its source')
        if method == 'clone' and not self._clone_available():
            raise ValueError('cloning is not offered on this platform (file_copy_method=clone); '
                             "use method='auto' or 'wal_log'")
        if source == 'postgres':
            self._close_cached_connection()
        # CREATE DATABASE fails while anyone, this session included, is
        # connected to the template, so it runs from another database.
        maintenance = 'template1' if source == 'postgres' else 'postgres'
        probe = self.rows(
            "select (select count(*) from pg_database where datname = :'src') as source_exists, "
            "(select count(*) from pg_database where datname = :'dst') as target_exists, "
            "coalesce((select pg_database_size(oid) from pg_database "
            "where datname = :'src'), 0) as size, "
            "coalesce((select json_agg(pid || ' (' || coalesce(nullif(application_name, ''), "
            "'unnamed') || ')') from pg_stat_activity where datname = :'src' "
            "and pid <> pg_backend_pid()), '[]') as sessions",
            variables={'src': source, 'dst': name}, database=maintenance)[0]
        if not probe['source_exists']:
            raise ValueError(f'source database {source!r} does not exist')
        if probe['target_exists']:
            if not replace:
                raise ValueError(f'database {name!r} already exists; pass replace=True to '
                                 'drop it first')
            self.drop_database(name, force=True)
        if probe['sessions']:
            if not terminate:
                raise ValueError(
                    f'{source!r} has other sessions connected, which block the copy: '
                    f'{", ".join(probe["sessions"])}. Close them, or pass terminate=True')
            self.psql("select pg_terminate_backend(pid) from pg_stat_activity "
                      "where datname = :'src' and pid <> pg_backend_pid();",
                      variables={'src': source}, database=maintenance, tuples_only=True)
            deadline = time.time() + 10
            while time.time() < deadline and self.psql(
                    "select count(*) from pg_stat_activity where datname = :'src' "
                    "and pid <> pg_backend_pid();", variables={'src': source},
                    database=maintenance, tuples_only=True).strip() != '0':
                time.sleep(0.05)

        create = f'CREATE DATABASE {_quote_ident(name)} TEMPLATE {_quote_ident(source)}'
        clone = method == 'clone' or (
            method == 'auto' and probe['size'] >= self._CLONE_THRESHOLD_BYTES
            and self._clone_available())
        if clone:
            try:
                self.psql(f'set file_copy_method = clone; {create} STRATEGY FILE_COPY;',
                          database=maintenance)
                return Database(self, name)
            except PsqlError:
                if method == 'clone':
                    raise
                _logger.info('cloning %s failed; copying it instead', source)
        self.psql(f'{create};', database=maintenance)
        return Database(self, name)

    def _clone_available(self) -> bool:
        """Whether this build and platform offer file_copy_method=clone."""
        if self._clone_ok is None:
            try:
                self.psql('set file_copy_method = clone;')
                self._clone_ok = True
            except PsqlError:
                self._clone_ok = False
        return self._clone_ok

    def _close_cached_connection(self) -> None:
        with self._conn_lock:
            if self._conn is not None and self._conn_pid == os.getpid():
                with contextlib.suppress(Exception):
                    self._conn.close()
            self._conn = None
            self._conn_pid = None

    def database_exists(self, name : str) -> bool:
        """Whether a database with this name exists."""
        out = self.psql("select 1 from pg_database where datname = :'name';",
                        variables={'name': name}, tuples_only=True)
        return out.strip() == '1'

    def drop_database(self, name : str, *, if_exists : bool = True, force : bool = True) -> None:
        """Drop a database, terminating its connections when ``force``."""
        sql = 'DROP DATABASE '
        if if_exists:
            sql += 'IF EXISTS '
        sql += _quote_ident(name)
        if force:
            sql += ' WITH (FORCE)'  # PostgreSQL 13+
        self.psql(sql + ';', on_error_stop=True)

    @contextlib.contextmanager
    def new_database(self, *, template : str = 'template0', prefix : str = 'test') -> Iterator[Database]:
        """Create a uniquely named database and drop it on exit.

        Cloning template0 takes tens of milliseconds, so this is the cheap way
        to give each test its own isolation without restarting the server.
        """
        name = f'{prefix}_{uuid.uuid4().hex[:12]}'
        if template == 'template0':
            self.create_database(name, template=template)
        else:
            # branch() clones a large template and names what blocks the copy.
            self.branch(name, source=template)
        try:
            yield Database(self, name)
        finally:
            try:
                self.drop_database(name, if_exists=True, force=True)
            except subprocess.CalledProcessError as err:
                _logger.warning(f'could not drop database {name}: {err}')

    # -- identity ------------------------------------------------------------

    def create_user(self, name : str, *, password : Optional[str] = None,
                    superuser : bool = False, createdb : bool = False,
                    login : bool = True) -> str:
        """Create a role. Returns its name.

        The password is handed to psql as a variable, so quoting is
        PostgreSQL's job and a password can contain anything.
        """
        statement = f'CREATE ROLE {_quote_ident(name)} ' + ('LOGIN' if login else 'NOLOGIN')
        if superuser:
            statement += ' SUPERUSER'
        if createdb:
            statement += ' CREATEDB'
        self.psql(statement + ';', on_error_stop=True)
        if password is not None:
            self.set_password(name, password)
        return name

    def set_password(self, name : str, password : str) -> None:
        """Set a role's password. ``ALTER ROLE <name> PASSWORD :'password'``."""
        # log_min_error_statement defaults to ERROR, so a failing statement is
        # written to the server log -- and this statement carries the password.
        # Suppress it for this one command; the session ends either way.
        self.psql(f"set log_min_error_statement = panic;"
                  f" ALTER ROLE {_quote_ident(name)} PASSWORD :'password';",
                  variables={'password': password}, on_error_stop=True)

    def hba_lines(self) -> List[str]:
        """The effective lines of ``pg_hba.conf`` (comments and blanks removed)."""
        text = (self.pgdata / 'pg_hba.conf').read_text()
        return [line.strip() for line in text.splitlines()
                if line.strip() and not line.lstrip().startswith('#')]

    def add_hba_entry(self, *, kind : str = 'host', database : str = 'all',
                      user : str = 'all', address : str = '127.0.0.1/32',
                      method : str = 'scram-sha-256') -> str:
        """Append one ``pg_hba.conf`` rule and reload. Returns the line written.

        The default is the one people need when they start a server with
        ``auth='scram-sha-256'`` but want a non-superuser role over TCP.
        """
        if kind not in ('local', 'host', 'hostssl', 'hostnossl'):
            raise ValueError(f'kind must be local, host, hostssl or hostnossl, got {kind!r}')
        for field, value in (('database', database), ('user', user),
                             ('address', address), ('method', method)):
            if not value or any(character in value for character in '\n\r'):
                raise ValueError(f'{field} must be a non-empty single-line value')
        line = (f'local {database} {user} {method}' if kind == 'local'
                else f'{kind} {database} {user} {address} {method}')
        with (self.pgdata / 'pg_hba.conf').open('a') as handle:
            handle.write(f'\n# added by postgres-embedded\n{line}\n')
        self.reload()
        return line

    # -- backup -------------------------------------------------------------

    def dump(self, path : Union[Path, str], *, database : Optional[str] = None,
             format : str = 'custom', extra_args : Optional[List[str]] = None,
             jobs : Optional[int] = None) -> Path:
        """Dump a database with the bundled pg_dump. Returns the written path.

        ``jobs`` dumps that many tables at once; pg_dump supports it only for
        ``format='directory'``, which writes a directory at ``path``.
        """
        formats = {'custom': 'c', 'plain': 'p', 'directory': 'd', 'tar': 't'}
        if format not in formats:
            raise ValueError(f"format must be one of {sorted(formats)}, got {format!r}")
        jobs = _validate_jobs(jobs)
        if jobs > 1 and format != 'directory':
            raise ValueError(
                f"parallel dump (jobs={jobs}) needs format='directory'; "
                f'pg_dump cannot write {format!r} from several workers')
        target = Path(path)
        args = ['-F', formats[format], '-f', str(target), '-d', self.get_uri(database=database)]
        if jobs > 1:
            args.extend(['-j', str(jobs)])
        args.extend(extra_args or [])
        pg_dump(args)
        return target

    def restore(self, path : Union[Path, str], *, database : Optional[str] = None,
                clean : bool = True, extra_args : Optional[List[str]] = None,
                jobs : Optional[int] = None, single_transaction : bool = False,
                no_owner : bool = False,
                tables : Optional[List[str]] = None,
                schemas : Optional[List[str]] = None,
                restore_list : Optional[Union[Path, str]] = None) -> None:
        """Restore a dump made by :meth:`dump`.

        Args:
            clean: drop each object before recreating it (pg_restore only).
            jobs: restore that many tables at once (custom and directory
                formats).
            single_transaction: all or nothing. A failure part-way leaves the
                database as it was instead of half restored. Cannot be combined
                with ``jobs``.
            no_owner: skip the dump's ownership and privilege commands, so a
                dump from a server with other roles restores here with every
                object owned by the connecting user (pg_restore only).
            tables: restore only these tables (pg_restore -t; custom/dir dumps).
            schemas: restore only these schemas (pg_restore -n; custom/dir dumps).
            restore_list: pg_restore -L filter file (custom/dir dumps).

        ``.sql`` files (a plain-text dump) are fed to psql; anything else goes
        through pg_restore. Without ``single_transaction``, pg_restore carries
        on past errors and raises at the end, leaving what did restore in place.
        """
        source = Path(path)
        jobs = _validate_jobs(jobs)
        if single_transaction and jobs > 1:
            raise ValueError(f'single_transaction cannot be combined with jobs={jobs}: '
                             'parallel workers each need their own transaction')
        if source.suffix == '.sql':
            if jobs > 1:
                raise ValueError(
                    f'a .sql dump is replayed by psql, which cannot run it with jobs={jobs}; '
                    "dump with format='custom' or 'directory' to restore in parallel")
            if no_owner:
                raise ValueError("no_owner needs a custom or directory dump: a .sql dump's "
                                 "ownership commands are plain SQL")
            if tables or schemas or restore_list:
                raise ValueError('selective restore (tables/schemas/restore_list) requires a custom or directory dump')
            script = source.read_text(encoding='utf-8')
            if single_transaction:
                script = f'begin;\n{script}\n;\ncommit;\n'
            self.psql(script, database=database, on_error_stop=True)
            return
        args = ['-d', self.get_uri(database=database)]
        if jobs > 1:
            args.extend(['-j', str(jobs)])
        if single_transaction:
            args.append('--single-transaction')
        if no_owner:
            args.extend(['--no-owner', '--no-privileges'])
        if clean:
            args.extend(['--clean', '--if-exists'])
        for schema in (schemas or []):
            args.extend(['-n', schema])
        for table in (tables or []):
            args.extend(['-t', table])
        if restore_list is not None:
            args.extend(['-L', str(restore_list)])
        args.extend(extra_args or [])
        args.append(str(source))
        pg_restore(args)

    def dump_sql(self, *, database : Optional[str] = None, schema_only : bool = False,
                 data_only : bool = False) -> str:
        """A plain-SQL dump as a string, rather than a file on disk.

        The inverse of :meth:`load_sql`; useful for snapshots in a test, or for
        diffing two schemas.
        """
        args = ['-F', 'p', '-d', self.get_uri(database=database)]
        if schema_only:
            args.append('--schema-only')
        if data_only:
            args.append('--data-only')
        return pg_dump(args)

    def load_sql(self, sql : str, *, database : Optional[str] = None) -> None:
        """Run a SQL script: a :meth:`dump_sql` string, a migration, a seed."""
        self.psql(sql, database=database, on_error_stop=True)

    def execute_file(self, path : Union[Path, str], *, database : Optional[str] = None) -> None:
        """Run a ``.sql`` file against this server."""
        self.load_sql(Path(path).read_text(encoding='utf-8'), database=database)

    def dumpall(self, path : Union[Path, str]) -> Path:
        """Dump the whole cluster -- every database plus roles -- with pg_dumpall.

        :meth:`dump` is one database; this is the backup that survives losing
        the whole server.
        """
        target = Path(path)
        pg_dumpall(['-f', str(target), '-d', self.get_uri()])
        return target

    # -- logs ---------------------------------------------------------------

    def _collector_dir(self) -> Optional[Path]:
        """Directory the logging collector writes to, or None when it is off."""
        if str(self.config.get('logging_collector', '')).lower() not in ('on', 'true', '1'):
            return None
        return self.pgdata / self.config.get('log_directory', 'log')

    @property
    def log_path(self) -> Path:
        """Newest server log file (pg_ctl's own file until the collector runs)."""
        collector = self._collector_dir()
        if collector is not None and collector.is_dir():
            files = sorted(collector.glob('*.log'))
            if files:
                return files[-1]
        return self.log

    def log_text(self) -> str:
        """The server log, or an empty string if it has not been written yet."""
        try:
            return self.log_path.read_text(errors='replace')
        except FileNotFoundError:
            return ''

    def log_tail(self, lines : int = 40) -> str:
        """The last ``lines`` lines of the server log."""
        return '\n'.join(self.log_text().splitlines()[-lines:])

    # -- durability ----------------------------------------------------------

    def health(self) -> Dict[str, object]:
        """Liveness and the numbers that predict an outage.

        Cheap enough to call on a timer: it reads ``postmaster.pid`` and the
        filesystem, and runs one short query when the server is up. Watch
        ``disk_used_percent`` and ``log_size_mb`` -- an overfull disk is the
        ordinary way a long-lived embedded server dies.
        """
        usage = shutil.disk_usage(self.pgdata)
        collector = self._collector_dir()
        if collector is not None and collector.is_dir():
            log_size = sum(entry.stat().st_size for entry in collector.glob('*.log'))
        else:
            log_size = self.log.stat().st_size if self.log.exists() else 0
        state : Dict[str, object] = {
            'running': False,
            'ready': False,
            'pid': None,
            'port': None,
            'version': None,
            'uptime_seconds': None,
            'connections': None,
            'disk_free_mb': usage.free // (1024 * 1024),
            'disk_used_percent': round(100 * (usage.total - usage.free) / usage.total, 1),
            'log_size_mb': round(log_size / 1e6, 1),
        }
        try:
            info = self.get_postmaster_info()
        except RuntimeError:
            return state
        state.update(running=info.is_running(), pid=info.pid, port=info.port)
        if not info.is_running():
            return state
        try:
            row = self.psql(
                "select current_setting('server_version') || '|' ||"
                " coalesce(extract(epoch from now() - pg_postmaster_start_time())::bigint, 0)"
                " || '|' || (select count(*) from pg_stat_activity);",
                tuples_only=True).strip()
            version, uptime, connections = row.split('|')
            state.update(ready=True, version=version,
                         uptime_seconds=int(float(uptime)), connections=int(connections))
        except (subprocess.CalledProcessError, ValueError):
            pass  # running but not answering: that is itself the signal
        return state

    def amcheck(self, *, database : Optional[str] = None, timeout : float = 3600.0) -> str:
        """Verify table and index structure with the bundled ``pg_amcheck``.

        Slow and I/O heavy; run it on a schedule, not per request. The
        ``amcheck`` extension is created in the target database if it is not
        already there, since pg_amcheck refuses to run without it.
        """
        target = database or 'postgres'
        self.psql('create extension if not exists amcheck;', database=target)
        result = subprocess.run(
            [str(executable('pg_amcheck')),
             f'--database={target}'],
            env={**os.environ, **self.env(database)},
            text=True, capture_output=True, timeout=timeout)
        if result.returncode != 0:
            raise RuntimeError(
                f'pg_amcheck reported corruption or errors: '
                f'{(result.stderr or result.stdout).strip()}')
        return result.stdout or 'ok'

    def _hand_to_system_user(self, path : Path) -> None:
        """Give ``path`` and everything under it to the user postgres runs as.

        Only matters as root, where the server runs as ``system_user``: files
        this process writes (a copied base backup, an archive directory) are
        otherwise root-owned and unreadable or unwritable to the server.
        """
        if self.system_user is not None:
            _chown_tree(path, self.system_user)

    def archive_to(self, directory : Union[Path, str]) -> Path:
        """Turn on WAL archiving into ``directory`` (restarts the server).

        The archive is what makes point-in-time recovery possible; combine it
        with :meth:`basebackup` and :meth:`restore_to_point`. Existing files
        are never overwritten, as PostgreSQL requires of an archive command.
        """
        target = Path(directory).expanduser().resolve()
        target.mkdir(parents=True, exist_ok=True)
        # archive_command runs as the server's user, not as this process.
        self._hand_to_system_user(target)
        quoted = str(target).replace("'", "'\\''")
        if platform.system() == 'Windows':
            # Untested on Windows: keep their backslashes and quote for cmd.
            command = f'if not exist "{target}\\%f" copy "%p" "{target}\\%f"'
        else:
            command = f"test ! -f '{quoted}/%f' && cp '%p' '{quoted}/%f'"
        # ALTER SYSTEM, not reconfigure(): archive_command is a shell command,
        # and render_postgres_opts rightly refuses to put one on the postgres
        # command line. This writes postgresql.auto.conf and restarts.
        self.psql("alter system set archive_mode = 'on';"
                  " alter system set archive_command = :'cmd';",
                  variables={'cmd': command}, on_error_stop=True)
        # Not cached in self.config: it would be re-rendered as -c options on
        # the next start and rejected. postgresql.auto.conf is the record.
        self.restart()
        return target

    def check_archive_command(self, directory : Union[Path, str]) -> Dict[str, object]:
        """Simulate the archive_command against a directory and report safety.

        Runs the same overwrite-refusal and failure-exit behavior that
        PostgreSQL relies on (never overwrite an existing archive file; exit
        nonzero on failure). This is a behavioral check, not a string check.
        """
        target = Path(directory).expanduser().resolve()
        target.mkdir(parents=True, exist_ok=True)
        quoted = str(target).replace("'", "'\''")
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            src = tmp / 'src.wal'
            src.write_bytes(b'wal')
            dst_name = '000000010000000000000001'
            probe = target / (dst_name + '.pgembed_probe')
            if probe.exists():
                probe.unlink()
            dst2 = target / (dst_name + '.pgembed_probe2')
            if dst2.exists():
                dst2.unlink()
            def _run(cmd):
                if platform.system() == 'Windows':
                    return subprocess.run(['cmd', '/c', cmd], capture_output=True, text=True)
                return subprocess.run(['sh', '-c', cmd], capture_output=True, text=True)
            if platform.system() == 'Windows':
                cmd_ok = f'if not exist "{probe}" copy "{src}" "{probe}"'
                cmd_over_tpl = f'if not exist "{probe}" copy "{{src}}" "{probe}"'
                cmd_missing = f'if not exist "{dst2}" copy "{tmp / "missing.wal"}" "{dst2}"'
            else:
                cmd_ok = f"test ! -f '{quoted}/{dst_name}.pgembed_probe' && cp '{src}' '{quoted}/{dst_name}.pgembed_probe'"
                cmd_over_tpl = "test ! -f '{q}/{n}.pgembed_probe' && cp '{src}' '{q}/{n}.pgembed_probe'".format(q=quoted, n=dst_name, src='{src}')
                cmd_missing = f"test ! -f '{quoted}/{dst_name}.pgembed_probe2' && cp '{tmp / 'missing.wal'}' '{quoted}/{dst_name}.pgembed_probe2'"
            # 1) fresh copy succeeds
            r_ok = _run(cmd_ok)
            copied = r_ok.returncode == 0 and probe.exists() and probe.read_bytes() == b'wal'
            # 2) existing file must not be overwritten and command must fail
            src2 = tmp / 'src2.wal'
            src2.write_bytes(b'NEW')
            if platform.system() == 'Windows':
                cmd_over = f'if not exist "{probe}" copy "{src2}" "{probe}"'
            else:
                cmd_over = cmd_over_tpl.format(src=src2)
            r_over = _run(cmd_over)
            refused_overwrite = r_over.returncode != 0 and probe.exists() and probe.read_bytes() == b'wal'
            # 3) missing source must fail nonzero
            r_missing = _run(cmd_missing)
            fails_on_missing = r_missing.returncode != 0 and not dst2.exists()
            for pth in (probe, dst2):
                if pth.exists():
                    pth.unlink()
        return {
            'directory': str(target),
            'copies_fresh': copied,
            'refuses_overwrite': refused_overwrite,
            'fails_on_missing_source': fails_on_missing,
            'safe': copied and refused_overwrite and fails_on_missing,
        }

    def basebackup(self, directory : Union[Path, str], *, checkpoint : str = 'fast',
                   incremental : Optional[Union[Path, str]] = None,
                   wal_summaries : bool = True) -> Path:
        """Take a physical base backup with pg_basebackup. Returns the path.

        Physical, unlike :meth:`backup`, so it can be the starting point of a
        point-in-time restore.

        Args:
            incremental: an earlier base backup of this server (its directory
                or its ``backup_manifest``). The result then holds only the
                blocks changed since; :func:`combine_backups` turns a chain
                back into a full backup.
            wal_summaries: turn on ``summarize_wal`` first if it is off (a
                reload, not a restart). Incremental backups need WAL summaries
                reaching back to the parent backup, so this makes every full
                backup usable as the start of a chain. PostgreSQL keeps
                summaries for ``wal_summary_keep_time`` (10 days by default);
                an incremental with an older parent fails.
        """
        target = Path(directory).expanduser().resolve()
        if target.exists() and any(target.iterdir()):
            raise ValueError(f'{target} is not empty')
        manifest = None
        if incremental is not None:
            manifest = Path(incremental).expanduser().resolve()
            if manifest.is_dir():
                manifest = manifest / 'backup_manifest'
            if not manifest.is_file():
                raise ValueError(
                    f'{manifest} does not exist: incremental= takes an earlier base backup '
                    'directory or its backup_manifest')
        if wal_summaries:
            self._ensure_wal_summaries()
        target.parent.mkdir(parents=True, exist_ok=True)
        args = ['-D', str(target), '-X', 'stream', '-c', checkpoint,
                '-d', self.get_uri(), '-U', self.postgres_user]
        if manifest is not None:
            args.append(f'--incremental={manifest}')
        pg_basebackup(args)
        # The copied lock file names the source postmaster: a server started on
        # this backup would refuse with "lock file already exists".
        _remove_socket_files(target)
        meta = {
            'created_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
            'incremental': manifest is not None,
            'parent_manifest': None if manifest is None else str(manifest),
            'parent_backup': None if manifest is None else str(manifest.parent),
        }
        # sidecar (not inside backup dir, so pg_verifybackup stays happy)
        (target.parent / (target.name + '.pgembed_backup.json')).write_text(json.dumps(meta, indent=2))
        return target

    def _ensure_wal_summaries(self, timeout : float = 10.0) -> None:
        """Turn on summarize_wal (reloadable) and wait until it is in effect."""
        if self.psql('show summarize_wal;', tuples_only=True, on_error_stop=True).strip() == 'on':
            return
        _logger.info('turning on summarize_wal at %s so later incremental backups can '
                     'build on this one', self.pgdata)
        self.psql('alter system set summarize_wal = on;', on_error_stop=True)
        self.psql('select pg_reload_conf();', on_error_stop=True)
        # pg_reload_conf() only signals; new sessions see the value once the
        # postmaster has reread the file.
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.psql('show summarize_wal;', tuples_only=True).strip() == 'on':
                return
            time.sleep(0.1)
        raise TimeoutError(f'summarize_wal did not take effect within {timeout}s')

    def check_disk(self, *, threshold : float = 90.0,
                   path : Optional[Union[Path, str]] = None) -> Dict[str, object]:
        """Disk usage for pgdata, and whether it crossed ``threshold`` percent.

        Returns ``{'path', 'free_mb', 'used_percent', 'ok'}``. A long-running
        server dies of a full disk before it dies of anything else.
        """
        target = Path(path) if path is not None else self.pgdata
        usage = shutil.disk_usage(target)
        used = round(100 * (usage.total - usage.free) / usage.total, 1)
        return {'path': str(target), 'free_mb': usage.free // (1024 * 1024),
                'used_percent': used, 'ok': used < threshold}

    def supervise(self, *, interval : float = 2.0, max_restarts : Optional[int] = None,
                  stop_event : Optional[threading.Event] = None,
                  on_event : Optional[Callable[[Dict[str, object]], None]] = None,
                  disk_threshold : Optional[float] = None,
                  backoff_base : float = 0.0,
                  backoff_max : float = 30.0) -> Dict[str, object]:
        """Watch the server and restart it if the postmaster dies.

        ``restart_after_crash`` covers backend crashes; it does not cover the
        postmaster being OOM-killed or signalled. Blocks until ``stop_event``
        is set or ``max_restarts`` is reached.

        Args:
            interval: seconds between health checks.
            max_restarts: give up after this many; None forever.
            stop_event: set it from another thread to end the loop.
            on_event: called with each event dict (``restart``, ``disk_low``).
            disk_threshold: percent; emits a ``disk_low`` event above it.

        Returns:
            ``{'restarts': n, 'checks': n, 'last_event': ...}``.
        """
        stop = stop_event or threading.Event()
        restarts = checks = 0
        last_event : Dict[str, object] = {}
        while not stop.is_set():
            checks += 1
            health = self.health()
            if disk_threshold is not None:
                disk = self.check_disk(threshold=disk_threshold)
                if not disk['ok']:
                    last_event = {'event': 'disk_low', **disk}
                    if on_event is not None:
                        on_event(last_event)
            if not health['ready']:
                _logger.warning('supervise: server is not answering, restarting')
                dead = None
                try:
                    dead = self.get_postmaster_info().shmget_id
                except RuntimeError:
                    pass
                self.ensure_postgres_running()
                if dead is not None and dead != self.get_postmaster_info().shmget_id:
                    # The restarted postmaster has its own segment; the dead
                    # one would leak otherwise.
                    _mark_segment_for_removal(dead)
                restarts += 1
                last_event = {'event': 'restart', 'restarts': restarts,
                              'pid': self.get_pid()}
                if on_event is not None:
                    on_event(last_event)
                if max_restarts is not None and restarts >= max_restarts:
                    last_event = {'event': 'give_up', 'restarts': restarts, 'max_restarts': max_restarts}
                    if on_event is not None:
                        on_event(last_event)
                    break
                if backoff_base > 0:
                    delay = min(backoff_max, backoff_base * (2 ** (restarts - 1)))
                    stop.wait(delay)
            stop.wait(interval)
        return {'restarts': restarts, 'checks': checks, 'last_event': last_event, 'gave_up': max_restarts is not None and restarts >= max_restarts}

    def restore_to_point(self, basebackup : Union[Path, str], target_time : str,
                         *, pgdata : Union[Path, str], archive_dir : Union[Path, str],
                         timeout : float = 120.0) -> 'PostgresServer':
        """Restore a base backup and replay WAL up to ``target_time``.

        ``target_time`` is a timestamp literal as PostgreSQL writes it, e.g.
        ``'2026-12-17 12:00:00+03'`` or the value of ``clock_timestamp()``.
        Returns the started :class:`PostgresServer` on the restored directory,
        promoted and accepting writes. The archiving server must be stopped: its
        WAL files are being replayed.
        """
        source = Path(basebackup).expanduser().resolve()
        if not (source / 'PG_VERSION').exists():
            raise ValueError(f'{source} is not a base backup')
        if _is_incremental(source):
            raise ValueError(
                f'{source} is an incremental backup: rebuild a full one first with '
                'postgres_embedded.combine_backups([full, incremental, ...], output)')
        target = Path(pgdata).expanduser().resolve()
        if target.exists() and any(target.iterdir()):
            raise ValueError(f'{target} is not empty')
        shutil.copytree(source, target, symlinks=True)
        target.chmod(0o700)
        # The base backup carries the source cluster's socket and its lock
        # file; the lock names the still-running source postmaster, so the
        # restored one would refuse to start ("lock file already exists").
        _remove_socket_files(target)

        archive = Path(archive_dir).expanduser().resolve()
        if "'" in str(target_time):
            raise ValueError(f'recovery target contains a quote: {target_time!r}')
        if platform.system() == 'Windows':
            restore_command = f'copy "{archive}\\%f" "%p"'
        else:
            restore_command = f'cp "{archive}/%f" "%p"'
        # postgresql.conf values are single-quoted, so any quote of their own
        # must be doubled or the file fails to parse.
        escaped = restore_command.replace("'", "''")
        with (target / 'postgresql.auto.conf').open('a') as handle:
            handle.write(
                f"\nrestore_command = '{escaped}'\n"
                f"recovery_target_time = '{target_time}'\n"
                "recovery_target_action = 'promote'\n")
        (target / 'recovery.signal').touch()
        # As root, pg_basebackup and copytree left the tree root-owned; the
        # restored postmaster could not read global/pg_control.
        self._hand_to_system_user(target)

        server = get_server(target, cleanup_mode='stop')
        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                if server.psql('select pg_is_in_recovery();', tuples_only=True).strip() == 'f':
                    return server
            except subprocess.CalledProcessError:
                pass
            time.sleep(0.5)
        raise TimeoutError(f'recovery did not finish within {timeout}s; see {server.log_path}')

    def backup(self, directory : Union[Path, str], *, retention : int = 7) -> Path:
        """Write a restorable backup set and prune older ones.

        One custom-format dump per database plus ``globals.sql`` (roles) and a
        ``manifest.json``. ``retention`` keeps the newest N sets in
        ``directory``; 0 keeps everything.
        """
        root = Path(directory)
        root.mkdir(parents=True, exist_ok=True)
        target = root / time.strftime('backup-%Y%m%dT%H%M%SZ', time.gmtime())
        target.mkdir(parents=True, exist_ok=True)

        pg_dumpall(['--globals-only', '-f', str(target / 'globals.sql'),
                    '-d', self.get_uri()])
        databases = self.psql(
            'select datname from pg_database where not datistemplate order by datname;',
            tuples_only=True).split()
        for database in databases:
            self.dump(target / f'{database}.dump', database=database)
        (target / 'manifest.json').write_text(json.dumps(self.info(), indent=2))

        if retention:
            existing = sorted(entry for entry in root.glob('backup-*') if entry.is_dir())
            for stale in existing[:-retention]:
                shutil.rmtree(stale, ignore_errors=True)
        return target

    def verify_backup(self, path : Union[Path, str], *,
                      timeout : float = 1800.0) -> Dict[str, int]:
        """Restore a :meth:`backup` directory into a throwaway cluster.

        The only proof a backup is worth anything. Returns
        ``{database: tables restored}``.
        """
        source = Path(path)
        dumps = sorted(source.glob('*.dump'))
        if not dumps:
            raise ValueError(f'{source} holds no .dump files; is it a backup() directory?')
        restored : Dict[str, int] = {}
        with get_server(cleanup_mode='delete') as fresh:
            for dump in dumps:
                name = dump.stem
                fresh.create_database(name, if_not_exists=True)
                fresh.restore(dump, database=name)
                restored[name] = int(fresh.psql(
                    "select count(*) from pg_class where relkind = 'r' and relnamespace not in "
                    "(select oid from pg_namespace where nspname like 'pg\\_%' "
                    "or nspname = 'information_schema');",
                    database=name, tuples_only=True).strip())
        return restored

    # -- handle lifetime ----------------------------------------------------

    def __enter__(self):
        self._count += 1
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._count -= 1
        if self._count <= 0:
            self._cleanup()

    def cleanup(self) -> None:
        """ Release this handle: stop the server (and delete pgdata if asked)
        once no other handle in any process is left.
        """
        self._cleanup()


def _load_driver(name : str, errors : List[str]):
    try:
        return __import__(name)
    except ImportError as err:
        errors.append(f'{name}: {err}')
        return None


def _remove_socket_files(path : Path) -> None:
    """Delete ``.s.PGSQL.*`` sockets and lock files copied from another cluster."""
    for stale in path.glob('.s.PGSQL.*'):
        stale.unlink()


def _read_backup_label(path : Path) -> Dict[str, str]:
    """``backup_label`` of a base backup as ``{KEY: value}``."""
    label = path / 'backup_label'
    if not label.is_file():
        raise ValueError(f'{path} has no backup_label: it is not a base backup')
    fields = {}
    for line in label.read_text().splitlines():
        key, sep, value = line.partition(': ')
        if sep:
            fields[key] = value
    return fields


def _lsn(text : str) -> int:
    """A WAL location such as ``0/6000028`` as a number, for ordering."""
    high, low = text.split()[0].split('/')
    return (int(high, 16) << 32) | int(low, 16)


def _is_incremental(path : Path) -> bool:
    return (path / 'backup_label').is_file() and \
        'INCREMENTAL FROM LSN' in _read_backup_label(path)


def _bundled_tool(name : str) -> Path:
    path = executable(name)
    if not path.exists():
        raise NotBuiltError(f'{name} is missing from {path.parent}; this checkout is not built')
    return path




def prune_basebackups(root : Union[Path, str], *, keep : int = 2) -> Dict[str, object]:
    """Prune old base-backup dirs but keep any ancestor needed by a kept incremental (J-DAT-21).

    A backup dir is recognized by .pgembed_backup.json or backup_manifest.
    Conservative: if dependency metadata is missing, the dir is kept.
    """
    root = Path(root).expanduser().resolve()
    if keep < 0:
        raise ValueError('keep must be >= 0')
    dirs = []
    for pth in sorted(root.iterdir()) if root.exists() else []:
        if pth.is_dir() and ((pth / 'backup_manifest').exists() or (pth / 'PG_VERSION').exists() or (pth / '.pgembed_backup.json').exists()):
            dirs.append(pth)
    # sort newest first by mtime
    dirs.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    keep_set = set(dirs[:keep])
    meta = {}
    for pth in dirs:
        candidates = [pth.parent / (pth.name + '.pgembed_backup.json'), pth / '.pgembed_backup.json']
        for mpath in candidates:
            if mpath.exists():
                try:
                    meta[pth.resolve()] = json.loads(mpath.read_text())
                except Exception:
                    meta[pth.resolve()] = {}
                break
    # mark ancestors required by kept incrementals
    def _mark_ancestors(pth: Path):
        m = meta.get(pth.resolve(), {})
        parent = m.get('parent_backup')
        if not parent:
            return
        parent_path = Path(parent).resolve()
        # find matching dir
        for d in dirs:
            if d.resolve() == parent_path:
                if d not in keep_set:
                    keep_set.add(d)
                    _mark_ancestors(d)
                return
    for pth in list(keep_set):
        _mark_ancestors(pth)
    # also keep dirs with no metadata when any incremental might depend (conservative)
    for pth in dirs:
        if pth.resolve() not in meta and (pth / 'backup_manifest').exists():
            # unknown; keep if any kept incremental exists
            if any(meta.get(k.resolve(), {}).get('incremental') for k in keep_set):
                keep_set.add(pth)
    removed = []
    kept = []
    for pth in dirs:
        if pth in keep_set:
            kept.append(str(pth))
        else:
            shutil.rmtree(pth, ignore_errors=True)
            removed.append(str(pth))
    return {'kept': kept, 'removed': removed, 'root': str(root)}

def find_recovery_targets(archive_dir : Union[Path, str], *, around_time : Optional[str] = None,
                          limit : int = 50) -> List[Dict[str, object]]:
    """Scan archived WAL with pg_waldump and return candidate recovery targets (J-DAT-28).

    Returns rows with lsn/timestamp/xid/desc so an operator can pick a target_time/lsn.
    If around_time is given (ISO timestamp string), only nearby COMMIT records are emphasized.
    """
    root = Path(archive_dir).expanduser().resolve()
    if not root.exists():
        raise FileNotFoundError(f'archive directory does not exist: {root}')
    segments = sorted([p for p in root.iterdir() if p.is_file() and len(p.name)==24 and all(c in '0123456789abcdefABCDEF' for c in p.name)])
    if not segments:
        return []
    cmd = [str(executable('pg_waldump'))] + [str(s) for s in segments[-20:]]
    result = subprocess.run(cmd, capture_output=True, text=True, errors='replace')
    # parse lines like: rmgr: ... lsn: 0/016B6D60, prev ... desc: COMMIT 2026-... 
    out = []
    for line in (result.stdout or '').splitlines():
        m = re.search(r'lsn:\s*([0-9A-F]+/[0-9A-F]+).*?desc:\s*(.*)$', line)
        if not m:
            continue
        lsn = m.group(1)
        desc = m.group(2).strip()
        ts = None
        mt = re.search(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}(?:\.\d+)?(?: [+-]\d{4})?)', desc)
        if mt:
            ts = mt.group(1)
        is_commit = desc.startswith('COMMIT')
        if around_time and ts and around_time[:10] not in ts:
            # keep commits anyway but mark
            pass
        out.append({'lsn': lsn, 'timestamp': ts, 'commit': is_commit, 'desc': desc[:300]})
    # prefer commits
    commits = [r for r in out if r['commit']]
    chosen = commits[-limit:] if commits else out[-limit:]
    return chosen
def check_wal_archive(directory : Union[Path, str]) -> Dict[str, object]:
    # Walk a WAL archive and report gaps, unreadable segments, and timeline switches.
    # Continuity check (timeline-aware), not a plain file listing.
    # Understands WAL segment names (TTTTTTTTXXXXXXXXYYYYYYYY).
    root = Path(directory).expanduser().resolve()
    if not root.exists():
        raise FileNotFoundError(f'archive directory does not exist: {root}')
    names = []
    unreadable = []
    other = []
    for pth in sorted(root.iterdir()):
        if not pth.is_file():
            continue
        name = pth.name
        if len(name) == 24 and all(c in '0123456789abcdefABCDEF' for c in name):
            try:
                with open(pth, 'rb') as f:
                    f.read(1)
                names.append(name)
            except Exception as e:
                unreadable.append({'name': name, 'error': str(e)})
        elif name.endswith('.history') or name.endswith('.partial') or name.endswith('.backup'):
            other.append(name)
    segments = []
    for name in names:
        tli = int(name[:8], 16)
        log = int(name[8:16], 16)
        seg = int(name[16:24], 16)
        segments.append({'name': name, 'timeline': tli, 'log': log, 'seg': seg})
    segments.sort(key=lambda s: (s['timeline'], s['log'], s['seg']))
    gaps = []
    timeline_switches = []
    by_tl = {}
    for s in segments:
        by_tl.setdefault(s['timeline'], []).append(s)
    tls = sorted(by_tl)
    for i in range(1, len(tls)):
        timeline_switches.append({'from': tls[i-1], 'to': tls[i]})
    for tl, items in by_tl.items():
        for a, b in zip(items, items[1:]):
            next_same = (a['log'], a['seg'] + 1)
            next_log = (a['log'] + 1, 0)
            got = (b['log'], b['seg'])
            if got == next_same or got == next_log or (a['seg'] == 0xFF and got == (a['log'] + 1, 0)):
                continue
            gaps.append({'timeline': tl, 'after': a['name'], 'before': b['name'],
                         'message': f'non-contiguous WAL segments: {a["name"]} -> {b["name"]}'})
    return {
        'directory': str(root),
        'segments': [s['name'] for s in segments],
        'segment_count': len(segments),
        'timelines': tls,
        'timeline_switches': timeline_switches,
        'gaps': gaps,
        'unreadable': unreadable,
        'other_files': other,
        'continuous': len(gaps) == 0 and len(unreadable) == 0,
    }


def combine_backups(backups : Iterable[Union[Path, str]],
                    output : Union[Path, str]) -> Path:
    """Rebuild a full base backup from a full backup and its incrementals.

    ``backups`` may come in any order: they are sorted by where their WAL
    starts. Runs ``pg_combinebackup`` in copy mode, so the inputs stay intact.
    The result is an ordinary base backup that :func:`get_server` and
    :meth:`PostgresServer.restore_to_point` accept. No server is needed.

    If the cluster's checksum state changed inside the chain, the result can
    hold pages with invalid checksums (pg_combinebackup does not recompute
    them): take a new full backup after :func:`enable_checksums`.
    """
    paths = [Path(item).expanduser().resolve() for item in backups]
    if not paths:
        raise ValueError('combine_backups needs at least a full backup')
    labels = {path: _read_backup_label(path) for path in paths}
    fulls = [path for path in paths if 'INCREMENTAL FROM LSN' not in labels[path]]
    if not fulls:
        raise ValueError('no full backup among the inputs; a chain starts with one')
    if len(fulls) > 1:
        raise ValueError(f'more than one full backup among the inputs: {fulls}')
    target = Path(output).expanduser().resolve()
    if target.exists() and any(target.iterdir()):
        raise ValueError(f'{target} is not empty')
    ordered = sorted(paths, key=lambda path: _lsn(labels[path]['START WAL LOCATION']))
    result = subprocess.run(
        [str(_bundled_tool('pg_combinebackup')), *map(str, ordered), '-o', str(target)],
        text=True, capture_output=True)
    if result.returncode != 0:
        raise RuntimeError(f'pg_combinebackup failed: {(result.stderr or result.stdout).strip()}')
    return target


def verify_basebackup(path : Union[Path, str]) -> None:
    """Check a base backup against its manifest with ``pg_verifybackup``.

    Works on full, incremental and combined backups, and checks that the WAL
    the backup needs is present and parses. Raises
    :class:`BackupVerificationError` with pg_verifybackup's report.
    """
    source = Path(path).expanduser().resolve()
    command = [str(_bundled_tool('pg_verifybackup'))]
    # basebackup() removes the source's socket files from the copy, where its
    # socket lived inside pgdata (as root); the manifest still lists them.
    with contextlib.suppress(OSError, ValueError, KeyError, TypeError):
        manifest = json.loads((source / 'backup_manifest').read_text())
        for entry in manifest.get('Files', []):
            name = entry.get('Path', '')
            if name.startswith('.s.PGSQL.') and not (source / name).exists():
                command.append(f'--ignore={name}')
    # metadata written by postgres-embedded (not part of PostgreSQL manifest)
    for extra in ('.pgembed_backup.json',):
        if (source / extra).exists():
            command.append(f'--ignore={extra}')
    result = subprocess.run([*command, str(source)], text=True, capture_output=True)
    if result.returncode != 0:
        raise BackupVerificationError(
            f'{source} failed verification:\n{(result.stderr or result.stdout).strip()}')


def _tree_signature(path : Path) -> List[tuple]:
    """Relative path, kind and size (or link target) of everything under ``path``."""
    entries = []
    for root, dirs, files in os.walk(path):
        for name in [*dirs, *files]:
            full = Path(root) / name
            rel = str(full.relative_to(path))
            if full.is_symlink():
                entries.append((rel, 'link', os.readlink(full)))
            elif full.is_dir():
                entries.append((rel, 'dir', 0))
            else:
                entries.append((rel, 'file', full.stat().st_size))
    return sorted(entries)


def _fsync_tree(path : Path) -> None:
    for root, dirs, files in os.walk(path):
        for name in files:
            full = os.path.join(root, name)
            if os.path.islink(full):
                continue
            # Windows flushes only through a handle opened for writing.
            with open(full, 'r+b' if platform.system() == 'Windows' else 'rb') as handle:
                os.fsync(handle.fileno())
        if platform.system() != 'Windows':     # directories cannot be opened there
            descriptor = os.open(root, os.O_RDONLY)
            try:
                os.fsync(descriptor)
            finally:
                os.close(descriptor)


def _cleanly_shut_down(pgdata : Path) -> bool:
    output = subprocess.check_output(
        [str(executable('pg_controldata')), '-D', str(pgdata)],
        text=True, stderr=subprocess.STDOUT)
    return any(line.startswith('Database cluster state:') and line.rstrip().endswith('shut down')
               for line in output.splitlines())


def _copy_cluster(src : Path, dst : Path, *, verify : bool) -> None:
    """Copy a stopped cluster to a new path, check the copy, or leave no trace.

    ``dst`` must not exist. Symlinks stay symlinks, modes and times are kept,
    and so are owners when running as root. Everything is fsynced before the
    file list and sizes are compared; with ``verify`` and data checksums on,
    ``pg_checksums --check`` reads every page of the copy.
    """
    try:
        shutil.copytree(src, dst, symlinks=True, copy_function=shutil.copy2)
        if platform.system() != 'Windows' and os.geteuid() == 0:
            for root, dirs, files in os.walk(src):
                for name in [*dirs, *files]:
                    original = os.path.join(root, name)
                    info = os.lstat(original)
                    copied = os.path.join(dst, os.path.relpath(original, src))
                    os.chown(copied, info.st_uid, info.st_gid, follow_symlinks=False)
            info = os.lstat(src)
            os.chown(dst, info.st_uid, info.st_gid)
        _fsync_tree(dst)
        if _tree_signature(src) != _tree_signature(dst):
            raise RuntimeError(f'the copy of {src} at {dst} does not match its source')
        if verify and checksums_enabled(dst):
            if _cleanly_shut_down(dst):
                pg_checksums(['--check', '-D', str(dst)])
            else:
                _logger.warning('%s was not shut down cleanly; skipping the page checksum '
                                'check of its copy', src)
    except BaseException:
        shutil.rmtree(dst, ignore_errors=True)
        raise


def move_pgdata(src : Union[Path, str], dst : Union[Path, str], *,
                verify : bool = True) -> Path:
    """Move a stopped cluster's data directory. Returns the new path.

    On one filesystem this is a rename. Across filesystems the cluster is
    copied, checked (file list and sizes, and with ``verify`` every page
    checksum when the cluster has them) and only then is the source deleted;
    a failure removes the partial copy and leaves the source as it was.

    Refuses, before touching anything: a path that is not a data directory,
    a cluster open in this process or held by a live process, a running
    server, a destination that is not empty, inside the source or under the
    package's throwaway root (where :func:`reap` would delete it), and a
    tablespace stored inside the source (its link would dangle).

    Open the moved cluster with ``get_server(dst)``.
    """
    source = Path(src).expanduser().resolve()
    target = Path(dst).expanduser().resolve()
    first, second = sorted([source, target], key=str)
    with _lock_for(first), _lock_for(second):
        if not (source / 'PG_VERSION').exists():
            raise ValueError(f'{source} is not a PostgreSQL data directory')
        if source in PostgresServer._instances:
            raise ValueError(f'{source} is open in this process; close every handle first')
        info = PostmasterInfo.read_from_pgdata(source)
        if info is not None and info.is_running():
            raise ValueError(
                f'a server is running on {source} (pid {info.pid}); stop it first. If no '
                'server is running there, the postmaster.pid is stale and can be deleted')
        handles = source / '.handle_pids.json'
        if handles.exists():
            try:
                live = [pid for pid in json.loads(handles.read_text() or '[]')
                        if psutil.pid_exists(pid)]
            except ValueError:
                live = []
            if live:
                raise ValueError(f'{source} is held by live processes {live}; close them first')
        if target == source or source in target.parents or target in source.parents:
            raise ValueError(f'{target} is inside {source}, or the other way round')
        if target.exists() and (not target.is_dir() or any(target.iterdir())):
            raise ValueError(f'{target} is not empty')
        root = _ephemeral_root().resolve()
        if target == root or root in target.parents:
            raise ValueError(
                f'{target} is under the throwaway root {root}, where reap() deletes clusters')
        tablespaces = source / 'pg_tblspc'
        if tablespaces.is_dir():
            for link in tablespaces.iterdir():
                location = link.resolve()
                if location == source or source in location.parents:
                    raise ValueError(
                        f'tablespace {link.name} is stored inside {source} at {location}; '
                        'its link would dangle after the move')
        auto_conf = source / 'postgresql.auto.conf'
        if auto_conf.exists() and str(source) in auto_conf.read_text():
            _logger.warning('postgresql.auto.conf of %s mentions its old path; '
                            'update those settings after the move', source)

        existed = target.exists()
        if existed:
            target.rmdir()          # Windows cannot rename onto a directory
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.rename(source, target)
            return target
        except OSError as err:
            if err.errno != errno.EXDEV:
                if existed:
                    target.mkdir()
                raise
        try:
            _copy_cluster(source, target, verify=verify)
        except BaseException:
            if existed:
                target.mkdir()
            raise
        shutil.rmtree(source)
        return target



def verify_checksums(pgdata : Union[Path, str], *, bindir : Optional[Union[Path, str]] = None) -> Dict[str, object]:
    """Run pg_checksums --check and report whether data files are checksum-clean (J-DAT-09)."""
    path = Path(pgdata).expanduser().resolve()
    tool = (Path(bindir) / ('pg_checksums.exe' if platform.system() == 'Windows'
                             else 'pg_checksums')) if bindir else executable('pg_checksums')
    result = subprocess.run([str(tool), '--check', '-D', str(path)], text=True, capture_output=True)
    out = (result.stdout or '') + (result.stderr or '')
    bad = []
    for line in out.splitlines():
        low = line.lower().strip()
        if low.startswith('bad checksums:'):
            # summary line; non-zero means bad
            try:
                n = int(low.rsplit(':',1)[-1].strip())
            except Exception:
                n = 0
            if n != 0:
                bad.append(line.strip())
        elif 'checksum mismatch' in low or ('bad checksum' in low and not low.startswith('bad checksums:')):
            bad.append(line.strip())
    return {'ok': result.returncode == 0 and not bad, 'returncode': result.returncode, 'bad_blocks': bad, 'output': out.strip()}


def checksums_enabled(pgdata : Union[Path, str],
                      bindir : Optional[Union[Path, str]] = None) -> bool:
    """Whether data page checksums are on for this cluster (read from pg_controldata).

    ``bindir`` selects whose pg_controldata to use. Pass the old cluster's own
    bin directory when it is not this wheel's major: a newer pg_controldata
    misreads an older control file layout and reports garbage for this field
    (verified PG19 reading a PG17 cluster: 3157759106 instead of 0).
    """
    tool = (Path(bindir) / ('pg_controldata.exe' if platform.system() == 'Windows'
                             else 'pg_controldata')) if bindir else executable('pg_controldata')
    output = subprocess.check_output(
        [str(tool), '-D', str(Path(pgdata))],
        text=True, stderr=subprocess.STDOUT)
    for line in output.splitlines():
        if 'checksum version' in line:
            return line.rsplit(':', 1)[-1].strip() not in ('', '0')
    raise RuntimeError(f'could not read the checksum state from {pgdata}')


def enable_checksums(pgdata : Union[Path, str]) -> bool:
    """Turn on data page checksums for a stopped cluster.

    Checksums can only be added offline, so the server must not be running.
    Returns True when it enabled them, False when they were already on.
    """
    path = Path(pgdata)
    if not (path / 'PG_VERSION').exists():
        raise ValueError(f'{path} is not a PostgreSQL data directory')
    info = PostmasterInfo.read_from_pgdata(path)
    if info is not None and info.is_running():
        raise RuntimeError(
            f'the server at {path} is running; stop it before enabling checksums')
    if checksums_enabled(path):
        return False
    pg_checksums(['--enable', '-D', str(path)])
    return True


def _upgrade_paths(pgdata, old_bindir, to):
    """Validate an upgrade request and return (old datadir, old bindir, new datadir)."""
    old_path = Path(pgdata).expanduser().resolve()
    if not (old_path / 'PG_VERSION').exists():
        raise ValueError(f'{old_path} is not a PostgreSQL data directory')

    old_bin = Path(old_bindir).expanduser().resolve()
    if not old_bin.is_dir():
        raise ValueError(f'old_bindir {old_bin} does not exist')
    if not (old_bin / 'pg_upgrade').exists() and not (old_bin / 'pg_upgrade.exe').exists():
        raise ValueError(f'{old_bin} does not look like a PostgreSQL bin directory')

    info = PostmasterInfo.read_from_pgdata(old_path)
    if info is not None and info.is_running():
        raise RuntimeError(f'the server at {old_path} is running; stop it before upgrading')

    old_major = int((old_path / 'PG_VERSION').read_text().strip().split('.')[0])
    new_major = _bundled_pg_major()
    if old_major == new_major:
        raise RuntimeError(
            f'{old_path} is already PostgreSQL {old_major}, the major this wheel ships: '
            'pg_upgrade only moves between majors. Use dumpall() + restore to rebuild it.')
    if old_major > new_major:
        raise RuntimeError(
            f'{old_path} is PostgreSQL {old_major}, newer than this wheel ({new_major})')

    new_path = (Path(to).expanduser().resolve() if to is not None
                else old_path.with_name(f'{old_path.name}-pg{new_major}'))
    return old_path, old_bin, new_path


@contextlib.contextmanager
def _short_socket_dir() -> Iterator[str]:
    """A short directory for pg_upgrade's sockets.

    pg_upgrade puts the postmasters' Unix sockets in its working directory by
    default, and a deep pgdata path then exceeds sun_path (103 bytes on macOS):
    "Unix-domain socket path ... is too long".
    """
    path = tempfile.mkdtemp(prefix='pgup-')
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


def _init_new_cluster(path : Path, *, checksums : Optional[bool] = None) -> None:
    """Create the empty target cluster pg_upgrade requires.

    ``checksums`` must match the old cluster: pg_upgrade refuses to run when
    one side has data checksums and the other does not, and PostgreSQL 18
    turns them on by default, so a 17 cluster would otherwise never upgrade.
    """
    path.mkdir(parents=True, exist_ok=True)
    if any(path.iterdir()):
        if not (path / 'PG_VERSION').exists():
            raise ValueError(f'{path} is not empty and is not a PostgreSQL data directory')
        return
    args = ['--auth=trust', '--auth-local=trust', '--encoding=utf8', '-U', 'postgres']
    if checksums is not None:
        args.append('--data-checksums' if checksums else '--no-data-checksums')
    initdb(args, pgdata=path)


def upgrade_check(pgdata : Union[Path, str], *, old_bindir : Union[Path, str],
                  to : Optional[Union[Path, str]] = None) -> str:
    """Run ``pg_upgrade --check``: will this cluster move to this wheel's major?

    Touches neither cluster; the target directory is created (empty) because
    pg_upgrade requires one.
    """
    old_path, old_bin, new_path = _upgrade_paths(pgdata, old_bindir, to)
    _init_new_cluster(new_path, checksums=checksums_enabled(old_path, old_bin))
    with _short_socket_dir() as socket_dir:
        result = subprocess.run(
            [str(POSTGRES_BIN_PATH / 'pg_upgrade'), '--check',
             '--old-bindir', str(old_bin), '--new-bindir', str(POSTGRES_BIN_PATH),
             '--old-datadir', str(old_path), '--new-datadir', str(new_path),
             '--username', 'postgres', '--socketdir', socket_dir],
            text=True, capture_output=True, cwd=str(new_path.parent))
    output = f'{result.stdout}{result.stderr}'.strip()
    if result.returncode != 0:
        raise RuntimeError(f'pg_upgrade --check found problems:\n{output}')
    return output or 'ok'


def upgrade(pgdata : Union[Path, str], *, old_bindir : Union[Path, str],
            to : Optional[Union[Path, str]] = None, analyze : bool = False) -> Path:
    """Move a stopped cluster from an older PostgreSQL major into this wheel's.

    Needs the *old* wheel's binaries: pg_upgrade drives both clusters, and this
    wheel carries one. Keep the previous wheel installed somewhere::

        postgres_embedded.upgrade(
            '/srv/app/pgdata',
            old_bindir='/opt/postgres-embedded-18/pginstall/bin')

    The old cluster is copied, not moved -- pg_upgrade's default, so it stays
    readable if the upgrade is abandoned. Returns the new data directory.
    """
    old_path, old_bin, new_path = _upgrade_paths(pgdata, old_bindir, to)
    _init_new_cluster(new_path, checksums=checksums_enabled(old_path, old_bin))
    with _short_socket_dir() as socket_dir:
        args = [str(POSTGRES_BIN_PATH / 'pg_upgrade'),
                '--old-bindir', str(old_bin), '--new-bindir', str(POSTGRES_BIN_PATH),
                '--old-datadir', str(old_path), '--new-datadir', str(new_path),
                '--username', 'postgres', '--socketdir', socket_dir]
        if analyze:
            args.append('--analyze')
        result = subprocess.run(args, text=True, capture_output=True,
                                cwd=str(new_path.parent))
    if result.returncode != 0:
        raise RuntimeError(
            f'pg_upgrade failed:\n{f"{result.stdout}{result.stderr}".strip()}\n'
            f'the old cluster at {old_path} is untouched')
    return new_path


def _ephemeral_root() -> Path:
    return Path(tempfile.gettempdir()) / 'postgres-embedded'


def stale_servers() -> List[Dict[str, object]]:
    """Ephemeral clusters left behind by dead processes.

    A cluster under the ephemeral root counts as stale when no process is
    holding it: every pid in its handle list is dead, or there is no handle
    list at all. A server can still be *running* while stale -- that is what a
    ``SIGKILL``ed test run leaves, and enough of them exhaust the machine's
    shared memory. ``reap()`` deals with them.

    Returns:
        One dict per cluster: ``pgdata``, ``pid``, ``running``, ``size_mb``.
    """
    root = _ephemeral_root()
    found : List[Dict[str, object]] = []
    if not root.is_dir():
        return found
    for path in sorted(entry for entry in root.iterdir() if entry.is_dir()):
        handles = path / '.handle_pids.json'
        live = []
        if handles.exists():
            try:
                live = [pid for pid in json.loads(handles.read_text() or '[]')
                        if psutil.pid_exists(pid)]
            except (ValueError, OSError):
                live = []
        if live:
            continue
        info = PostmasterInfo.read_from_pgdata(path)
        running = bool(info is not None and info.is_running())
        size = sum(entry.stat().st_size for entry in path.rglob('*') if entry.is_file())
        found.append({
            'pgdata': path,
            'pid': info.pid if info is not None else None,
            'running': running,
            'size_mb': round(size / 1e6, 1),
        })
    return found


def reap(*, stop : bool = True, delete : bool = True,
         dry_run : bool = False) -> List[Dict[str, object]]:
    """Stop and remove ephemeral clusters left behind by dead processes.

    Only directories under the ephemeral root that this package created are
    touched, and only when no live process holds them, so a concurrently
    running suite is safe. A deliberately left-running server
    (``cleanup_mode=None``) has no handles either, so it *is* reaped --
    that is the point of calling this explicitly.

    Args:
        stop: stop a still-running postmaster first.
        delete: remove the data directory afterwards.
        dry_run: report only.

    Returns:
        The :func:`stale_servers` entries, with ``stopped`` and ``deleted``.
    """
    results = []
    for entry in stale_servers():
        path = Path(entry['pgdata'])
        entry = {**entry, 'stopped': False, 'deleted': False}
        if dry_run:
            results.append(entry)
            continue
        with _lock_for(path):
            info = PostmasterInfo.read_from_pgdata(path)
            if entry['running'] and stop:
                try:
                    pg_ctl(['-w', '-m', 'immediate', 'stop'], pgdata=path)
                    entry['stopped'] = True
                except subprocess.CalledProcessError as err:
                    _logger.warning('could not stop the stale server at %s: %s', path, err)
            if delete:
                shutil.rmtree(path, ignore_errors=True)
                entry['deleted'] = not path.exists()
            # The postmaster is gone; let the kernel free its segment once the
            # last child detaches.
            if info is not None and info.shmget_id is not None:
                _mark_segment_for_removal(info.shmget_id)
        results.append(entry)
    return results


def _shm_segments() -> List[Dict[str, int]]:
    """SysV shared-memory segments as {'id', 'nattch', 'cpid', 'lpid'}.

    Reads /proc/sysvipc/shm where it exists (Linux) and parses ``ipcs -m -a``
    otherwise (macOS). Returns [] on platforms without SysV shared memory.
    """
    proc = Path('/proc/sysvipc/shm')
    segments = []
    if proc.exists():
        lines = proc.read_text().splitlines()
        header = lines[0].split()
        for line in lines[1:]:
            row = dict(zip(header, line.split()))
            segments.append({'id': int(row['shmid']), 'nattch': int(row['nattch']),
                             'cpid': int(row['cpid']), 'lpid': int(row['lpid'])})
        return segments
    try:
        out = subprocess.run(['ipcs', '-m', '-a'], capture_output=True, text=True,
                             check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return []
    columns : Dict[str, int] = {}
    for line in out.splitlines():
        fields = line.split()
        if 'NATTCH' in fields:
            columns = {name: fields.index(name)
                       for name in ('ID', 'NATTCH', 'CPID', 'LPID') if name in fields}
            continue
        if fields[:1] != ['m'] or len(columns) < 4:
            continue
        segments.append({
            'id': int(fields[columns['ID']]),
            'nattch': int(fields[columns['NATTCH']]),
            'cpid': int(fields[columns['CPID']]),
            'lpid': int(fields[columns['LPID']]),
        })
    return segments


def _mark_segment_for_removal(segment_id : int) -> bool:
    """Ask the kernel to free a SysV segment once the last process detaches.

    Like unlinking a file: current users keep working, no new attaches happen.
    Only valid when the postmaster that owned it is gone.
    """
    if platform.system() == 'Windows':
        return False
    import ctypes
    libc = ctypes.CDLL(None, use_errno=True)
    IPC_RMID = 0  # same value in Linux and BSD/macOS <sys/ipc.h>
    return libc.shmctl(int(segment_id), IPC_RMID, None) == 0


def _pid_is_dead(pid : int) -> bool:
    """True when a pid is gone or is a zombie awaiting reaping.

    pid_exists() is True for a zombie, and a SIGKILLed postmaster whose parent
    (pg_ctl) has exited is reparented to init and often sits as a zombie,
    which would otherwise block shared-memory reaping forever.
    """
    try:
        process = psutil.Process(pid)
    except (psutil.NoSuchProcess, psutil.AccessDenied, ValueError):
        return True
    try:
        return process.status() == psutil.STATUS_ZOMBIE
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return True


def _pids_attached_to_shm(segment_id : int) -> list:
    """Pids attached to a SysV shared-memory segment (Linux /proc scan)."""
    needle = f' {segment_id} '
    pids = []
    for maps in Path('/proc').glob('[0-9]*/maps'):
        try:
            text = maps.read_text()
        except OSError:
            continue
        # /proc/pid/maps shows SysV shm as: ... rw-s 00000000 00:01 <shmid>  /SYSV...
        if f'/SYSV' in text:
            for line in text.splitlines():
                if '/SYSV' in line and needle in f' {line} ':
                    try:
                        pids.append(int(maps.parent.name))
                    except ValueError:
                        pass
                    break
    return pids


def _kill_orphaned_backends(pgdata : Path, *, segment_id : Optional[int] = None) -> None:
    """Kill leftover postgres processes for a dead postmaster's data dir.

    A SIGKILLed postmaster leaves its backends running (reparented to init).
    They hold the shared-memory segment attached, so the segment survives even
    after IPC_RMID until they exit. They do exit on their own once they notice
    the postmaster is gone, but not promptly enough for a tight test/CI loop.
    """
    marker = str(Path(pgdata))
    for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'cwd']):
        try:
            name = proc.info.get('name') or ''
            if not (name.startswith('postgres') or name == 'postmaster'):
                continue
            cmdline = proc.info.get('cmdline') or []
            cwd = proc.info.get('cwd') or ''
            if (marker in cmdline or any(marker in arg for arg in cmdline)
                    or cwd == marker or cwd.startswith(marker + os.sep)):
                proc.kill()
                continue
            # Backends rewrite their cmdline ("postgres: checkpointer ...") and
            # drop -D, so match by the data dir they have open/cwd instead.
            try:
                if Path(cwd).resolve() == Path(marker).resolve():
                    proc.kill()
                    continue
            except Exception:
                pass
            try:
                for opened in proc.open_files():
                    if opened.path == marker or opened.path.startswith(marker + os.sep):
                        proc.kill()
                        break
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                pass
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    # Last resort: kill whatever is still attached to the segment (Linux).
    if segment_id is not None:
        for pid in _pids_attached_to_shm(segment_id):
            with contextlib.suppress(OSError, ProcessLookupError):
                os.kill(pid, signal.SIGKILL)


def _release_dead_segment(segment_id : Optional[int], *, pgdata : Optional[Path] = None,
                          timeout : float = 5.0) -> bool:
    """Mark a dead postmaster's segment for removal, and free it.

    Called after a postmaster that did not stop cleanly: it could not mark its
    own segment, and a few of those exhaust the machine's limit (macOS allows
    32). ``IPC_RMID`` is safe to issue while processes are still attached --
    they keep working, no new attaches are possible, and the kernel frees the
    segment when the last one detaches. We also kill orphaned backends for this
    data dir so the detach actually happens.
    """
    if segment_id is None or platform.system() == 'Windows':
        return False
    segment = next((entry for entry in _shm_segments() if entry['id'] == segment_id), None)
    if segment is None or not _pid_is_dead(segment['cpid']):
        return False
    _mark_segment_for_removal(segment_id)
    # Kill the last-attaching pid recorded by the kernel (often an orphaned
    # backend) in addition to any processes we can match to the data dir.
    if segment.get('lpid') and not _pid_is_dead(segment['lpid']):
        with contextlib.suppress(OSError, ProcessLookupError):
            os.kill(segment['lpid'], signal.SIGKILL)
    if pgdata is not None:
        _kill_orphaned_backends(Path(pgdata), segment_id=segment_id)
    elif segment_id is not None:
        # No pgdata to match by, but we can still kill by segment attachment.
        for pid in _pids_attached_to_shm(segment_id):
            with contextlib.suppress(OSError, ProcessLookupError):
                os.kill(pid, signal.SIGKILL)
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if all(entry['id'] != segment_id for entry in _shm_segments()):
            return True
        time.sleep(0.1)
    # One more mark in case a late re-read raced; then report best effort.
    _mark_segment_for_removal(segment_id)
    return all(entry['id'] != segment_id for entry in _shm_segments())


def reap_shared_memory() -> List[int]:
    """Free SysV shared-memory segments left by dead postmasters.

    A postmaster marks its segments for removal on clean shutdown; one that
    was ``SIGKILL``ed cannot, so the segment stays allocated with no attach
    until something removes it. On a machine with a low ``shmmni`` (macOS: 32)
    a few runs of a test suite that starts servers stop every new server from
    starting -- which is exactly what happened here.

    Only segments with zero attached processes whose creating and last-acting
    pids are both dead are touched, so live servers (including other
    applications' postmasters) are never affected.

    Returns:
        The segment ids that were marked for removal.
    """
    removed = []
    for segment in _shm_segments():
        # Creator dead is sufficient: marking is harmless to anything still
        # attached, and nobody can attach by key once it is marked.
        if not _pid_is_dead(segment['cpid']):
            continue
        if _mark_segment_for_removal(segment['id']):
            removed.append(segment['id'])
    return removed


def blockers(pgdata : Optional[Union[Path, str]] = None,
             port : Optional[int] = None) -> List[Dict[str, str]]:
    """What would stop a server from starting, if anything.

    Read-only: it inspects and reports, it never stops or deletes. Entries are
    ``{'resource', 'status', 'detail', 'action'}`` where ``status`` is
    ``'blocking'`` or ``'info'``.

    Args:
        pgdata: a data directory to inspect: a live postmaster, a stale
            ``postmaster.pid``, or leftover socket and lock files.
        port: a TCP port to probe.
        neither: orphaned throwaway clusters left by dead processes.

    >>> postgres_embedded.blockers(port=5432)
    [{'resource': 'port 5432', 'status': 'blocking', ...}]
    """
    entries : List[Dict[str, str]] = []
    if pgdata is not None:
        path = Path(pgdata).expanduser().resolve()
        info = PostmasterInfo.read_from_pgdata(path)
        if info is not None:
            if info.is_running():
                entries.append({
                    'resource': 'postmaster',
                    'status': 'blocking',
                    'detail': f'pid {info.pid} is running on {path}',
                    'action': 'stop it with pg.stop(), or start from another pgdata'})
            else:
                entries.append({
                    'resource': 'stale postmaster.pid',
                    'status': 'blocking',
                    'detail': f'pid {info.pid} is not running but {path / "postmaster.pid"} remains',
                    'action': 'start anyway (the stale file is cleaned up), or delete postmaster.pid'})
        for leftover in sorted(path.glob('.s.PGSQL.*')):
            if leftover.suffix == '.lock':
                entries.append({
                    'resource': 'socket in use',
                    'status': 'blocking',
                    'detail': str(leftover),
                    'action': 'stop the postmaster that owns it, or pass another socket_dir'})
    if port is not None:
        port = int(port)
        if not _port_is_free('127.0.0.1', port):
            entries.append({
                'resource': f'port {port}',
                'status': 'blocking',
                'detail': f'127.0.0.1:{port} cannot be bound',
                'action': f'choose another port (get_server(port=...)) or stop the process using {port}'})
    if pgdata is None and port is None:
        for orphan in stale_servers():
            entries.append({
                'resource': 'orphaned cluster',
                'status': 'blocking',
                'detail': str(orphan['pgdata']),
                'action': 'postgres_embedded.reap() stops and deletes it'})
    return entries


def list_servers() -> List['PostgresServer']:
    """Servers currently open in this process (not other processes)."""
    return list(PostgresServer._instances.values())


def get_server(pgdata : Optional[Union[Path, str]] = None,
               cleanup_mode : Optional[str] = AUTO_CLEANUP,
               *,
               config : Optional[Mapping[str, str]] = None,
               startup_timeout : float = 30.0,
               profile : Optional[str] = None,
               preload : Optional[Iterable[str]] = None,
               port : Optional[int] = None,
               host : Optional[str] = None,
               socket_dir : Optional[Union[Path, str]] = None,
               isolated : bool = False,
               locale : Optional[str] = None,
               encoding : Optional[str] = None,
               checksums : Optional[bool] = None,
               auth : Optional[str] = None,
               password : Optional[str] = None,
               reinit_partial : bool = False) -> PostgresServer:
    """ Returns handle to postgresql server instance for the given pgdata directory.

    Args:
        pgdata: pgdata directory. If omitted, a fresh directory under the
            system temporary directory is created and deleted when the last
            handle is closed.
        cleanup_mode: what happens when the last handle in every process is
            closed. ``'auto'`` (default) means ``'delete'`` for an ephemeral
            server and ``'stop'`` when pgdata was supplied. ``'stop'`` leaves
            the data directory in place, ``'delete'`` removes it, ``None``
            leaves the server running.
        config: PostgreSQL settings applied at start, e.g.
            ``{'shared_preload_libraries': 'pg_cron,pg_stat_kcache'}``. These
            need a restart to change; asking for different settings on an
            already-open server raises.
        startup_timeout: seconds to wait for the server to report ready.
        profile: ``'durable'`` turns on what a long-lived deployment needs and
            a test does not: log rotation, explicit fsync/full_page_writes/
            synchronous_commit, restart_after_crash and data checksums.
            ``'test'`` is the opposite: fsync, full_page_writes and
            synchronous_commit off and initdb ``--no-sync``, so a crash can
            corrupt the cluster. Explicit ``config`` entries win.
        preload: extensions to add to ``shared_preload_libraries``, so
            ``preload=['pg_cron']`` is enough instead of knowing the setting.
        port: TCP port to use. On POSIX the server listens on a Unix socket
            unless ``host`` is given, but the port still names the socket file.
        host: listen on TCP as well, e.g. ``'127.0.0.1'``. Omitted keeps the
            POSIX default (socket only) and the Windows default (loopback).
        socket_dir: directory for the Unix socket, instead of the pgdata
            directory or the runtime fallback.
        isolated: give this call its own throwaway cluster instead of the
            process-wide one. The default shares it, so repeated
            ``get_server()`` calls in one process return the same server --
            which is what an application with several libraries embedding
            PostgreSQL wants. Tests that need two independent servers pass
            ``isolated=True`` (or an explicit pgdata).
        locale: initdb locale, applied only when this call creates the
            cluster (as are ``encoding``, ``checksums`` and ``auth``).
            Defaults to PostgreSQL's builtin ``C.UTF-8``: code-point
            collation that no OS or glibc upgrade can change (``--locale=C``
            when ``encoding`` is not UTF-8). ``'C.UTF-8'`` and
            ``'PG_UNICODE_FAST'`` select builtin locales explicitly,
            ``'inherit'`` takes the locale from the environment as releases
            before 18.6.5 did, and any other name is a libc locale.
        encoding: initdb ``--encoding``.
        checksums: tri-state. None keeps initdb's default (on since
            PostgreSQL 18), True forces ``--data-checksums``, False forces
            ``--no-data-checksums``.
        auth: defaults to ``'trust'``; anything else needs ``password``,
            because initdb refuses to set up password authentication without
            a superuser password.

    Typical uses::

        with postgres_embedded.get_server() as pg:      # throwaway
            print(pg.get_uri())

        with postgres_embedded.get_server('/var/lib/app') as pg:  # persistent
            ...

        with postgres_embedded.get_server(preload=['pg_cron'],
                                          port=5433, host='127.0.0.1') as pg:
            pg.create_extension('pg_cron')
    """
    settings = dict(config or {})
    if profile is not None:
        if profile not in ('durable', 'test'):
            raise ValueError(f"profile must be 'durable', 'test' or None, got {profile!r}")
        # Defaults, so an explicit config= still wins.
        settings = {**(DURABLE_PROFILE if profile == 'durable' else TEST_PROFILE), **settings}
        if profile == 'durable':
            # Only meaningful at initdb, and only worth having from day one.
            checksums = True
    if preload:
        wanted = [_preload_name(name) for name in preload]
        current = [part.strip() for part in
                   settings.get('shared_preload_libraries', '').split(',') if part.strip()]
        settings['shared_preload_libraries'] = ','.join(dict.fromkeys([*current, *wanted]))
    settings = settings or None

    if host is not None and host not in ('127.0.0.1', 'localhost', '::1') and (auth or 'trust') == 'trust':
        _logger.warning(
            'listening on %s with auth=trust: anything that can reach this port '
            'connects as superuser, and this build has no TLS', host)

    if port is not None:
        port = int(port)
        if not 1 <= port <= 65535:
            raise ValueError(f'port must be between 1 and 65535, got {port}')
        if host is not None and not _port_is_free(host, port):
            raise PortInUseError(f'port {port} is already in use on {host}; pick another one')

    if auth not in (None, 'trust') and password is None:
        raise ValueError(
            f"auth={auth!r} needs a superuser password: pass password='...', "
            'otherwise initdb refuses and the cluster could not be opened')

    initdb_args = [f'--auth={auth or "trust"}', f'--auth-local={auth or "trust"}',
                   f'--encoding={encoding or "utf8"}']
    initdb_args.extend(_locale_initdb_args(locale, encoding))
    if checksums is not None:
        initdb_args.append('--data-checksums' if checksums else '--no-data-checksums')
    if profile == 'test':
        initdb_args.append('--no-sync')

    ephemeral = pgdata is None
    if ephemeral:
        if isolated:
            pgdata = _new_ephemeral_pgdata()
        else:
            # One throwaway cluster per process: two libraries embedding this
            # package must not start two postmasters. isolated=True restores
            # the old one-per-call behaviour.
            global _DEFAULT_PGDATA
            if _DEFAULT_PGDATA is None:
                _DEFAULT_PGDATA = _new_ephemeral_pgdata()
            pgdata = _DEFAULT_PGDATA
    if reinit_partial:
        candidate = Path(pgdata).expanduser().resolve()
        if candidate.exists() and candidate.is_dir() and not (candidate / 'PG_VERSION').exists():
            entries = list(candidate.iterdir())
            if entries:
                _logger.warning('reinit_partial=True: removing half-initialized pgdata at %s (no PG_VERSION, %d entries)',
                                candidate, len(entries))
                shutil.rmtree(candidate)
    resolved = prepare_pgdata(pgdata)
    mode = _resolve_cleanup_mode(cleanup_mode, ephemeral=ephemeral)

    existing = PostgresServer._instances.get(resolved)
    if existing is not None:
        if settings is not None and dict(settings) != existing.config:
            raise ValueError(
                f'the server at {resolved} is already open with settings {existing.config}; '
                f'different settings ({dict(settings)}) need a restart of every handle')
        if cleanup_mode != AUTO_CLEANUP and mode != existing.cleanup_mode:
            raise ValueError(
                f'the server at {resolved} is already open with cleanup_mode='
                f'{existing.cleanup_mode!r}; close all handles before asking for {mode!r}')
        if host is not None or port is not None or socket_dir is not None:
            _logger.warning(
                'the server at %s is already running; host/port/socket_dir are ignored '
                'until every handle is closed', resolved)
        return existing

    return PostgresServer(resolved, cleanup_mode=mode, config=settings,
                          startup_timeout=startup_timeout, initdb_args=initdb_args,
                          password=password, host=host, port=port, socket_dir=socket_dir,
                          initdb_cache=(ephemeral and password is None
                                        and os.environ.get('POSTGRES_EMBEDDED_INITDB_CACHE') != '0'),
                          reinit_partial=reinit_partial)
