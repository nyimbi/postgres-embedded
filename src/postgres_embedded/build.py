"""What this wheel is, and how to build other extensions against it.

The install tree is relocatable and carries ``pg_config``, ``pgxs.mk`` and the
server headers, so a third-party extension can be compiled against the wheel
without any system PostgreSQL::

    env = postgres_embedded.pgxs_env()
    subprocess.run(['make', 'USE_PGXS=1'], env=env)

``pgxs_env()`` is needed because ``pgxs.mk`` defaults ``PG_CONFIG`` to whatever
``pg_config`` is first on ``PATH`` -- which is the system PostgreSQL, not this
wheel.
"""

from pathlib import Path
from typing import Dict, Optional
import os
import platform
import subprocess
import sys

from ._commands import POSTGRES_BIN_PATH, executable
from .errors import NotBuiltError
from .extensions import list_extensions

PGINSTALL = Path(__file__).parent / 'pginstall'
PG_CONFIG_BIN = executable('pg_config')
_MISSING = (
    f'pg_config is missing from {POSTGRES_BIN_PATH}. This checkout has not been '
    'built: run `make` at the repository root, or install the wheel.'
)


def package_version() -> Optional[str]:
    """Installed version of this package, or None when it is not installed."""
    try:
        from importlib.metadata import PackageNotFoundError, version
    except ImportError:  # pragma: no cover
        return None
    try:
        return version('postgres-embedded')
    except PackageNotFoundError:
        return None


def _run_pg_config(name : str) -> str:
    if not PG_CONFIG_BIN.exists():
        raise NotBuiltError(_MISSING)
    out = subprocess.check_output([str(PG_CONFIG_BIN), f'--{name}'], text=True)
    return out.strip()


def pg_config(name : str) -> str:
    """One value from the bundled ``pg_config``.

    Useful names: ``bindir``, ``pkglibdir``, ``includedir-server``, ``sharedir``,
    ``pgxs``, ``version``, ``configure``.
    """
    return _run_pg_config(name)


def pgxs_env(base : Optional[Dict[str, str]] = None) -> Dict[str, str]:
    """Environment for building a PGXS extension against this wheel.

    Returns ``base`` (default: ``os.environ``) with ``PATH`` prefixed by the
    bundled ``bin`` and ``PG_CONFIG`` pointed at the bundled binary.
    """
    env = dict(os.environ if base is None else base)
    env['PG_CONFIG'] = str(PG_CONFIG_BIN)
    env['PATH'] = os.pathsep.join([str(POSTGRES_BIN_PATH), env.get('PATH', '')])
    # Extensions that link PostGIS or PROJ need the library directory too.
    env.setdefault('LD_LIBRARY_PATH', str(PGINSTALL / 'lib'))
    env.setdefault('DYLD_LIBRARY_PATH', str(PGINSTALL / 'lib'))
    return env


def build_info() -> Dict[str, object]:
    """Version, platform and extension inventory of this wheel.

    Answers "what am I actually running?" in one call, which is what a bug
    report needs; nothing here starts a server.
    """
    postgres_version = None
    if PG_CONFIG_BIN.exists():
        # "PostgreSQL 19.0" -> "19.0"
        postgres_version = _run_pg_config('version').replace('PostgreSQL', '').strip() or None

    return {
        'package_version': package_version(),
        'postgres_version': postgres_version,
        'extensions': list_extensions(),
        'platform': sys.platform,
        'machine': platform.machine(),
        'python': platform.python_version(),
    }


def capabilities() -> Dict[str, object]:
    """What this wheel can do, for branching on facts instead of exceptions.

    >>> postgres_embedded.capabilities()['vector']
    True
    """
    extensions = list_extensions()
    return {
        'postgres_version': (build_info()['postgres_version']),
        'platform': sys.platform,
        'windows': sys.platform == 'win32',
        'extensions': sorted(extensions),
        'vector': 'vector' in extensions,
        'postgis': 'postgis' in extensions,
        'age': 'age' in extensions,
        'pg_cron': 'pg_cron' in extensions,
        'preload_required': [name for name in
                             ('pg_cron', 'pg_stat_statements', 'pg_stat_kcache', 'pg_qualstats')
                             if name in extensions],
        # PostgreSQL 18 and later enable data checksums at initdb by default.
        'data_checksums_default': True,
    }
