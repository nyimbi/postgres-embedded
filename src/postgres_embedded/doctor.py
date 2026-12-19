"""``postgres_embedded.doctor()``: check that this machine can run the bundled
server, and say what to do about anything that would get in the way.

Also available as ``python -m postgres_embedded --doctor``.
"""

import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List

from ._commands import POSTGRES_BIN_PATH

OK, WARN, FAIL = 'ok', 'warn', 'fail'

#: Longest Unix socket path, including the file name (sun_path less the NUL).
_SOCKET_PATH_LIMIT = 103 if platform.system() == 'Darwin' else 107


def _result(check : str, status : str, detail : str, hint : str = '') -> Dict[str, str]:
    assert status in (OK, WARN, FAIL)
    return {'check': check, 'status': status, 'detail': detail, 'hint': hint}


def _binaries() -> Dict[str, str]:
    suffix = '.exe' if platform.system() == 'Windows' else ''
    versions = []
    for name in ('postgres', 'initdb', 'pg_ctl', 'psql'):
        path = POSTGRES_BIN_PATH / f'{name}{suffix}'
        if not path.exists():
            return _result('binaries', FAIL, f'{name} is missing from {POSTGRES_BIN_PATH}',
                           'reinstall the wheel; a source checkout needs `make` first')
        try:
            out = subprocess.run([str(path), '-V'], capture_output=True, text=True, timeout=30)
        except OSError as error:
            return _result('binaries', FAIL, f'{name} does not run: {error}',
                           'the wheel may be for another platform or architecture')
        if out.returncode != 0:
            return _result('binaries', FAIL, f'{name} -V failed: {out.stderr.strip()}',
                           'a shared library is probably missing; run it by hand to see which')
        versions.append(out.stdout.strip().split()[-1])
    if len(set(versions)) != 1:
        return _result('binaries', FAIL, f'mixed versions: {versions}', 'reinstall the wheel')
    return _result('binaries', OK, f'PostgreSQL {versions[0]} at {POSTGRES_BIN_PATH}')


def _timezones() -> Dict[str, str]:
    share = POSTGRES_BIN_PATH.parent / 'share'
    if (share / 'timezone' / 'UTC').exists() and (share / 'timezonesets').is_dir():
        return _result('timezone data', OK, f'bundled in {share}')
    return _result('timezone data', FAIL, f'no timezone database under {share}',
                   "initdb and the server cannot start without it; reinstall the wheel")


def _socket_path() -> Dict[str, str]:
    if platform.system() == 'Windows':
        return _result('socket path', OK, 'Windows uses TCP on 127.0.0.1')
    from .postgres_server import _RUNTIME_PATH
    candidate = str(Path(_RUNTIME_PATH) / '.s.PGSQL.65535.lock')
    if len(candidate) <= _SOCKET_PATH_LIMIT:
        return _result('socket path', OK, f'{_RUNTIME_PATH} ({len(candidate)} of '
                       f'{_SOCKET_PATH_LIMIT} bytes)')
    return _result('socket path', WARN,
                   f'{_RUNTIME_PATH} is too long for a socket ({len(candidate)} > '
                   f'{_SOCKET_PATH_LIMIT} bytes); servers fall back to a short directory',
                   'nothing to do unless that fallback is unwritable')


def _shared_memory() -> Dict[str, str]:
    system = platform.system()
    if system == 'Windows':
        return _result('shared memory', OK, 'Windows does not use System V segments')
    from .postgres_server import _shm_segments
    limit = None
    try:
        if system == 'Darwin':
            limit = int(subprocess.run(['sysctl', '-n', 'kern.sysv.shmmni'], capture_output=True,
                                       text=True, timeout=10).stdout.strip())
        else:
            limit = int(Path('/proc/sys/kernel/shmmni').read_text().strip())
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    used = len(_shm_segments())
    if limit is None:
        return _result('shared memory', OK, f'{used} segments in use (limit unknown)')
    detail = f'{used} of {limit} System V segments in use'
    hint = ('postgres_embedded.reap_shared_memory() frees segments left by killed servers'
            + ('; macOS allows only 32 by default' if system == 'Darwin' else ''))
    if used >= limit - 1:
        return _result('shared memory', FAIL, detail + ': a new server cannot start', hint)
    if used >= 0.8 * limit:
        return _result('shared memory', WARN, detail, hint)
    return _result('shared memory', OK, detail)


def _stale() -> Dict[str, str]:
    from .postgres_server import stale_servers
    stale = stale_servers()
    if not stale:
        return _result('stale servers', OK, 'none')
    return _result('stale servers', WARN,
                   f'{len(stale)} throwaway server(s) outlived their process',
                   'postgres_embedded.reap() stops and deletes them')


def _disk() -> Dict[str, str]:
    where = tempfile.gettempdir()
    free = shutil.disk_usage(where).free
    detail = f'{free / 2**30:.1f} GiB free in {where}'
    hint = 'throwaway clusters live there; free space or set TMPDIR'
    if free < 100 * 2**20:
        return _result('temp space', FAIL, detail, hint)
    if free < 2**30:
        return _result('temp space', WARN, detail, hint)
    return _result('temp space', OK, detail)


def _privileges() -> Dict[str, str]:
    if platform.system() == 'Windows':
        import ctypes
        try:
            admin = bool(getattr(ctypes, 'windll').shell32.IsUserAnAdmin())
        except (AttributeError, OSError):
            admin = False
        if admin:
            return _result('privileges', WARN, 'running as Administrator',
                           'PostgreSQL drops to a restricted token; directories made with '
                           'tempfile.mkdtemp() are unreadable to it')
        return _result('privileges', OK, 'ordinary user')
    if os.geteuid() == 0:
        return _result('privileges', OK,
                       'running as root: servers run as the postgres_embedded system user')
    return _result('privileges', OK, 'ordinary user')


def _line_editing() -> Dict[str, str]:
    system = platform.system()
    psql = POSTGRES_BIN_PATH / ('psql.exe' if system == 'Windows' else 'psql')
    tool = {'Darwin': ['otool', '-L'], 'Linux': ['ldd']}.get(system)
    if tool is None or shutil.which(tool[0]) is None:
        return _result('psql line editing', OK, 'not checked on this platform')
    out = subprocess.run([*tool, str(psql)], capture_output=True, text=True, timeout=30).stdout
    library = re.search(r'lib(edit|readline)[^\s/]*', out)
    if library:
        return _result('psql line editing', OK, f'psql links {library.group(0)}')
    if b'editrc' in psql.read_bytes():
        return _result('psql line editing', OK, 'psql has libedit built in')
    return _result('psql line editing', OK, 'psql has no line editing or history')


def _initdb_cache() -> Dict[str, str]:
    from .postgres_server import _initdb_cache_root
    root = _initdb_cache_root()
    if os.environ.get('POSTGRES_EMBEDDED_INITDB_CACHE') == '0':
        return _result('initdb cache', OK, 'off (POSTGRES_EMBEDDED_INITDB_CACHE=0)')
    entries = [path.parent for path in root.glob('*/*/PG_VERSION')] if root.exists() else []
    size = sum(f.stat().st_size for entry in entries for f in entry.rglob('*') if f.is_file())
    return _result('initdb cache', OK,
                   f'{len(entries)} cluster(s), {size / 2**20:.0f} MiB in {root}')


def _blockers() -> Dict[str, str]:
    from .postgres_server import blockers
    entries = blockers()
    if not entries:
        return _result('blockers', OK, 'nothing is blocking a start')
    first = entries[0]
    return _result('blockers', WARN,
                   f"{len(entries)} blocking resource(s), first: {first['resource']} "
                   f"({first['detail']})", first['action'])


def _start() -> Dict[str, str]:
    from .postgres_server import get_server
    try:
        with get_server(isolated=True) as pg:
            pg.create_extensions(['vector', 'postgis'])
            version = pg.psql('show server_version;', tuples_only=True).strip()
    except Exception as error:      # reported, not raised: this is a diagnosis
        return _result('server start', FAIL, f'{type(error).__name__}: {error}'[:500],
                       'the checks above usually say why')
    return _result('server start', OK,
                   f'started {version}, created vector and postgis (GEOS and PROJ load)')


def doctor(*, start : bool = True) -> List[Dict[str, str]]:
    """Check this machine and return one dict per check, each with ``check``,
    ``status`` (``'ok'``, ``'warn'`` or ``'fail'``), ``detail`` and ``hint``.

    ``start=True`` also starts a throwaway server and creates the ``vector``
    and ``postgis`` extensions in it, which takes about a second.
    """
    checks = [_binaries, _timezones, _socket_path, _shared_memory, _stale, _blockers,
              _disk, _privileges, _line_editing, _initdb_cache]
    results = []
    for check in checks:
        try:
            results.append(check())
        except Exception as error:
            results.append(_result(check.__name__.strip('_').replace('_', ' '), WARN,
                                   f'could not check: {error}'))
    if start and results[0]['status'] != FAIL:
        results.append(_start())
    return results


def exit_code(results : List[Dict[str, str]]) -> int:
    """1 if any check failed, else 0."""
    return 1 if any(result['status'] == FAIL for result in results) else 0


def format_report(results : List[Dict[str, str]]) -> str:
    width = max(len(result['check']) for result in results)
    lines = []
    for result in results:
        lines.append(f"{result['status'].upper():<4}  {result['check']:<{width}}  "
                     f"{result['detail']}")
        if result['hint'] and result['status'] != OK:
            lines.append(f"{'':<4}  {'':<{width}}  hint: {result['hint']}")
    return '\n'.join(lines)


if __name__ == '__main__':      # pragma: no cover
    report = doctor()
    print(format_report(report))
    sys.exit(exit_code(report))
