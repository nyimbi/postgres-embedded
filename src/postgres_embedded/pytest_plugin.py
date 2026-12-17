"""pytest fixtures: one server per session, one database per test.

Registered automatically through the ``pytest11`` entry point, so installing
the package is enough::

    def test_something(pg_conn):
        assert pg_conn.execute("select 1").fetchone() == (1,)

Fixtures:

``pg``            session-scoped :class:`~postgres_embedded.PostgresServer`
``pg_uri``        session-scoped connection URI for the default database
``pg_database``   function-scoped fresh :class:`~postgres_embedded.Database`
``pg_conn``       function-scoped DBAPI connection to that database

Options:

``--pgdata=PATH``      use (or create) this cluster instead of a temporary one
``--pg-cleanup-mode``  auto (default), stop, delete or none
``--pg-config=K=V``    a PostgreSQL setting applied at start; repeatable
``--pg-extension=NAME`` enable this extension once per session; repeatable
``--pg-port=PORT``     TCP port for the session server
``--pg-host=HOST``     listen on this host (TCP) instead of the Unix socket
``--pg-dump-on-failure=DIR``
                      write a cluster dump and the log tail for each failing test
``--pg-template-extension=NAME``
                      install this extension once into a template database
                      that every test database is cloned from; repeatable
``--pg-migrations=DIR``
                      apply these migrations (``PostgresServer.migrate``) to
                      the template once per session
``--pg-template-sql=PATH``
                      run this SQL file, or every ``*.sql`` in this directory,
                      in the template after the migrations; repeatable
"""

from contextlib import suppress
from pathlib import Path
from typing import Dict, Optional
import re

import pytest

from .postgres_server import Database, PostgresServer, get_server

#: Name of the per-session template built from --pg-template-extension.
_TEMPLATE_NAME = 'embedded_postgres_template'

_CLEANUP_CHOICES = ('auto', 'stop', 'delete', 'none')


def pytest_addoption(parser) -> None:
    group = parser.getgroup('postgres-embedded')
    group.addoption(
        '--pgdata', dest='pgdata', default=None, metavar='PATH',
        help='cluster directory for the pg fixture (default: a temporary one, deleted afterwards)')
    group.addoption(
        '--pg-cleanup-mode', dest='pg_cleanup_mode', default='auto',
        choices=_CLEANUP_CHOICES,
        help='what to do with the cluster at session end (default: auto)')
    group.addoption(
        '--pg-config', dest='pg_config', action='append', default=[], metavar='KEY=VALUE',
        help='PostgreSQL setting applied at server start, e.g. fsync=off; repeatable')
    group.addoption(
        '--pg-extension', dest='pg_extension', action='append', default=[], metavar='NAME',
        help='enable this extension once for the session, e.g. pgvector; repeatable')
    group.addoption(
        '--pg-template-extension', dest='pg_template_extension', action='append',
        default=[], metavar='NAME',
        help='install this extension into a template every test database is cloned '
             'from, e.g. postgis; repeatable')
    group.addoption(
        '--pg-migrations', dest='pg_migrations', default=None, metavar='DIR',
        help='apply the *.sql migrations in DIR to the template every test database '
             'is cloned from')
    group.addoption(
        '--pg-template-sql', dest='pg_template_sql', action='append', default=[],
        metavar='PATH',
        help='run this SQL file (or every *.sql in this directory) in the template, '
             'after --pg-migrations; repeatable')
    group.addoption(
        '--pg-dump-on-failure', dest='pg_dump_on_failure', default=None, metavar='DIR',
        help='on failure, write pg_dumpall output and the server log to DIR')
    group.addoption(
        '--pg-port', dest='pg_port', type=int, default=None, metavar='PORT',
        help='TCP port for the session server')
    group.addoption(
        '--pg-host', dest='pg_host', default=None, metavar='HOST',
        help='listen on HOST (TCP) instead of a Unix socket')


def parse_config_items(items) -> Dict[str, str]:
    """Turn ``['a=1', 'b=2']`` into ``{'a': '1', 'b': '2'}``."""
    config = {}
    for item in items:
        key, sep, value = item.partition('=')
        key = key.strip()
        if not sep or not key:
            raise pytest.UsageError(f'--pg-config expects KEY=VALUE, got {item!r}')
        config[key] = value.strip()
    return config


def _cleanup_mode(config) -> Optional[str]:
    mode = config.getoption('pg_cleanup_mode')
    return None if mode == 'none' else mode


@pytest.fixture(scope='session')
def pg(request) -> PostgresServer:
    config = parse_config_items(request.config.getoption('pg_config'))
    extensions = request.config.getoption('pg_extension')
    with get_server(
        request.config.getoption('pgdata'),
        cleanup_mode=_cleanup_mode(request.config),
        config=config or None,
        # An extension that needs preloading gets it automatically.
        preload=extensions or None,
        port=request.config.getoption('pg_port'),
        host=request.config.getoption('pg_host'),
    ) as server:
        if extensions:
            server.create_extensions(extensions)
        yield server


@pytest.fixture(scope='session')
def pg_template(request, pg: PostgresServer) -> str:
    """Template database every test database is cloned from.

    ``template0`` unless an option asks for more: extensions, migrations and
    SQL are applied once here rather than once per test, so a test still gets
    an isolated database for the price of a copy. The template is rebuilt at
    every session start, so a persistent ``--pgdata`` never serves a schema
    from an older run.
    """
    extensions = request.config.getoption('pg_template_extension')
    migrations = request.config.getoption('pg_migrations')
    sql_paths = request.config.getoption('pg_template_sql')
    if not (extensions or migrations or sql_paths):
        return 'template0'
    pg.drop_database(_TEMPLATE_NAME, if_exists=True, force=True)
    pg.create_database(_TEMPLATE_NAME, template='template0')
    if extensions:
        pg.create_extensions(extensions, database=_TEMPLATE_NAME)
    if migrations:
        pg.migrate(migrations, database=_TEMPLATE_NAME)
    for item in sql_paths:
        path = Path(item)
        for script in (sorted(path.glob('*.sql')) if path.is_dir() else [path]):
            pg.psql(script.read_text(), database=_TEMPLATE_NAME)
    return _TEMPLATE_NAME


@pytest.fixture(scope='session')
def pg_uri(pg: PostgresServer) -> str:
    return pg.get_uri()


@pytest.fixture
def pg_database(pg: PostgresServer, pg_template: str) -> Database:
    with pg.new_database(template=pg_template) as database:
        yield database


@pytest.fixture
def pg_conn(pg_database: Database):
    connection = pg_database.connect()
    try:
        yield connection
    finally:
        with suppress(Exception):
            connection.rollback()
        with suppress(Exception):
            connection.close()


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    """Write a dump and the log tail when a test using the pg fixture fails.

    Waiting until `call` (not setup) means a server that failed to start is
    diagnosed by its own traceback, not by an empty dump.
    """
    report = yield
    target = item.config.getoption('pg_dump_on_failure')
    if not target or report.when != 'call' or not report.failed:
        return report
    server = getattr(item, 'funcargs', {}).get('pg')
    if server is None:
        return report
    out = Path(target)
    out.mkdir(parents=True, exist_ok=True)
    stem = re.sub(r'[^A-Za-z0-9_.-]+', '_', item.nodeid).strip('_')[:150]
    try:
        server.dumpall(out / f'{stem}.sql')
    except Exception as error:  # a dump failure must not mask the test failure
        (out / f'{stem}.dump-error').write_text(str(error))
    (out / f'{stem}.log').write_text(server.log_text()[-200_000:])
    return report
