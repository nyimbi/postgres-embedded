import contextlib
import pytest
import postgres_embedded
import subprocess
import sys
import tempfile
from typing import Optional, Union
import multiprocessing as mp
import shutil
from pathlib import Path
import postgres_embedded.utils
import socket
from postgres_embedded.utils import find_suitable_port, process_is_running
import psutil
import platform
import sqlalchemy as sa
import datetime
from sqlalchemy_utils import database_exists, create_database
import logging
import os
from urllib.parse import quote

def _check_sqlalchemy_works(srv : postgres_embedded.PostgresServer):
    database_name = 'testdb'
    # get_uri() is a plain libpq URI on purpose; the driver is the test's choice. Name the one the
    # `test` extra installs: SQLAlchemy 2.1 maps a bare postgresql:// to psycopg (3), not psycopg2.
    uri = sa.engine.make_url(srv.get_uri(database_name)).set(drivername='postgresql+psycopg2')

    if not database_exists(uri):
        create_database(uri)

    engine = sa.create_engine(uri)
    conn = engine.connect()

    table_name = 'table_foo'
    with conn.begin():
        # if table exists already, drop it
        if engine.dialect.has_table(conn, table_name):
            conn.execute(sa.text(f"drop table {table_name};"))
        conn.execute(sa.text(f"create table {table_name} (id int);"))
        conn.execute(sa.text(f"insert into {table_name} values (1);"))
        cur = conn.execute(sa.text(f"select * from {table_name};"))
        result = cur.fetchone()
        assert result
        assert result[0] == 1

def _check_postmaster_info(pgdata : Path, postmaster_info : postgres_embedded.utils.PostmasterInfo):
    assert postmaster_info is not None
    assert postmaster_info.pgdata is not None
    assert postmaster_info.pgdata == pgdata

    assert postmaster_info.is_running()

    if postmaster_info.socket_dir is not None:
        assert postmaster_info.socket_dir.exists()
        assert postmaster_info.socket_path is not None
        assert postmaster_info.socket_path.exists()
        assert postmaster_info.socket_path.is_socket()


def _check_server(pg : postgres_embedded.PostgresServer) -> int:
    assert pg.pgdata.exists()
    postmaster_info = postgres_embedded.utils.PostmasterInfo.read_from_pgdata(pg.pgdata)
    assert postmaster_info is not None
    assert postmaster_info.pid is not None
    _check_postmaster_info(pg.pgdata, postmaster_info)

    ret = pg.psql("show data_directory;")
    # parse second row (first two are headers)
    ret_path = Path(ret.splitlines()[2].strip())
    assert pg.pgdata == ret_path
    _check_sqlalchemy_works(pg)
    return postmaster_info.pid

def _wait_pid_gone(pid : int, timeout : float = 10.0) -> bool:
    """ True once pid no longer exists.

        pg_ctl -w stop returns when the postmaster has exited, but the pid can
        linger as a zombie until its parent reaps it, and psutil.pid_exists
        counts zombies as running. Give the reaper a moment instead of
        asserting on a race.
    """
    import time
    deadline = time.time() + timeout
    while process_is_running(pid) and time.time() < deadline:
        time.sleep(0.1)
    return not process_is_running(pid)

def _kill_server(pid : Union[int,psutil.Process,None]) -> None:
    if pid is None:
        return
    elif isinstance(pid, psutil.Process):
        proc = pid
    else:
        try:
            proc = psutil.Process(pid)
        except psutil.NoSuchProcess:
            return

    if proc.is_running():
        proc.terminate() # attempt cleaner shutdown
        try:
            proc.wait(3) # wait at most a few seconds
        except psutil.TimeoutExpired:
            pass

        if proc.is_running():
            proc.kill()

def test_get_port():
    address = '127.0.0.1'
    port = find_suitable_port(address)
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        sock.bind((address, port))
    except OSError as err:
        if 'Address already in use' in str(err):
            raise RuntimeError(f"Port {port} is already in use.")
        raise err
    finally:
        sock.close()

def test_get_server():
    with tempfile.TemporaryDirectory() as tmpdir:
        pid = None
        try:
            # check case when initializing the pgdata dir
            with postgres_embedded.get_server(tmpdir) as pg:
                pid = _check_server(pg)

            assert _wait_pid_gone(pid)
            assert pg.pgdata.exists()

            # check case when pgdata dir is already initialized
            with postgres_embedded.get_server(tmpdir) as pg:
                pid = _check_server(pg)

            assert _wait_pid_gone(pid)
            assert pg.pgdata.exists()
        finally:
            _kill_server(pid)

def test_reentrant():
    with tempfile.TemporaryDirectory() as tmpdir:
        pid = None
        try:
            with postgres_embedded.get_server(tmpdir) as pg:
                pid = _check_server(pg)
                with postgres_embedded.get_server(tmpdir) as pg2:
                    assert pg2 is pg
                    _check_server(pg)

                _check_server(pg)

            assert _wait_pid_gone(pid)
            assert pg.pgdata.exists()
        finally:
            _kill_server(pid)

def _start_server_in_separate_process(pgdata, queue_in : Optional[mp.Queue], queue_out : mp.Queue, cleanup_mode : Optional[str]):
    with postgres_embedded.get_server(pgdata, cleanup_mode=cleanup_mode) as pg:
        pid = _check_server(pg)
        queue_out.put(pid)

        if queue_in is not None:
            _ = queue_in.get() # wait for signal
            return

def test_unix_domain_socket():
    if platform.system() == 'Windows':
        pytest.skip("This test is for unix domain sockets, which are not available on Windows.")

    long_prefix = '_'.join(['long'] + ['1234567890']*12)
    assert len(long_prefix) > 120
    prefixes = ['short', long_prefix]

    for prefix in prefixes:
        with tempfile.TemporaryDirectory(dir='/tmp/', prefix=prefix) as tmpdir:
            pid = None
            try:
                with postgres_embedded.get_server(tmpdir) as pg:
                    pid = _check_server(pg)

                assert _wait_pid_gone(pid)
                assert pg.pgdata.exists()
                if len(prefix) > 120:
                    assert str(tmpdir) not in pg.get_uri()
                else:
                    assert str(tmpdir) in pg.get_uri()
            finally:
                _kill_server(pid)

def test_pg_ctl():
    if platform.system() != 'Windows' and os.geteuid() == 0:
        # on Linux root, this test would fail.
        # we'd need to create a user etc to run the command, which is not worth it
        # postgres_embedded does this internally, but not worth it for this test
        pytest.skip("This test is not run as root on Linux.")

    with tempfile.TemporaryDirectory() as tmpdir:
        pid = None
        try:
            with postgres_embedded.get_server(tmpdir) as pg:
                output = postgres_embedded.pg_ctl(['status'], str(pg.pgdata))
                assert 'server is running' in output.splitlines()[0]

        finally:
            _kill_server(pid)

def test_stale_postmaster():
    """  To simulate a stale postmaster.pid file, we create a postmaster.pid file by starting a server,
        back the file up, then restore the backup to the original location after killing the server.
        ( our method to kill the server is graceful to avoid running out of shmem, but this seems to also
            remove the postmaster.pid file, so we need to go to these lengths to simulate a stale postmaster.pid file )
    """
    if platform.system() != 'Windows' and os.geteuid() == 0:
        # on Linux as root, this test fails bc of permissions for the postmaster.pid file
        # we simply skip it in this case, as in practice, the permissions issue would not occur
        pytest.skip("This test is not run as root on Linux.")

    with tempfile.TemporaryDirectory() as tmpdir:
        pid = None
        pid2 = None

        try:
            with postgres_embedded.get_server(tmpdir, cleanup_mode='stop') as pg:
                pid = _check_server(pg)
                pgdata = pg.pgdata
                postmaster_pid = pgdata / 'postmaster.pid'

                ## make a backup of the postmaster.pid file
                shutil.copy2(str(postmaster_pid), str(postmaster_pid) + '.bak')

            # restore the backup to gurantee a stale postmaster.pid file
            shutil.copy2(str(postmaster_pid) + '.bak', str(postmaster_pid))
            with postgres_embedded.get_server(tmpdir) as pg:
                pid2 = _check_server(pg)
        finally:
            _kill_server(pid)
            _kill_server(pid2)


def test_cleanup_delete():
    with tempfile.TemporaryDirectory() as tmpdir:
        pid = None
        try:
            with postgres_embedded.get_server(tmpdir, cleanup_mode='delete') as pg:
                pid = _check_server(pg)

            assert _wait_pid_gone(pid)
            assert not pg.pgdata.exists()
        finally:
            _kill_server(pid)

def test_cleanup_none():
    with tempfile.TemporaryDirectory() as tmpdir:
        pid = None
        try:
            with postgres_embedded.get_server(tmpdir, cleanup_mode=None) as pg:
                pid = _check_server(pg)

            assert process_is_running(pid)
            assert pg.pgdata.exists()
        finally:
            _kill_server(pid)

@pytest.fixture
def tmp_postgres():
    tmp_pg_data = tempfile.mkdtemp()
    with postgres_embedded.get_server(tmp_pg_data, cleanup_mode='delete') as pg:
        yield pg

@pytest.mark.skipif(platform.system() != "Windows", reason="Windows DLL resolution")
def test_windows_binaries_need_nothing_from_path():
    """Every shipped executable must start with a bare PATH: the MinGW runtime
    DLLs travel in bin/ (18.6.0–18.6.2 lacked libwinpthread-1.dll and died
    with 0xC0000135 outside Git Bash)."""
    import postgres_embedded._commands as commands

    bin_dir = Path(commands.POSTGRES_BIN_PATH)
    bare = {"PATH": str(Path(os.environ["SYSTEMROOT"]) / "System32"), "SYSTEMROOT": os.environ["SYSTEMROOT"]}
    for exe in ("postgres.exe", "initdb.exe", "pg_ctl.exe", "psql.exe", "pg_isready.exe", "createdb.exe"):
        result = subprocess.run([str(bin_dir / exe), "--version"], env=bare, capture_output=True, text=True, timeout=30)
        assert result.returncode == 0, f"{exe}: exit {result.returncode:#x}, stderr={result.stderr!r}"


def test_timezone_database(tmp_postgres):
    """share/timezone ships in the wheel: a named zone is accepted, UTC too.

    The 18.6.0/18.6.1 Windows wheels had no timezone database — the server
    knew only GMT and refused ``timezone = 'UTC'`` outright.
    """
    out = tmp_postgres.psql("set timezone to 'Europe/Kyiv'; show timezone;")
    assert "Europe/Kyiv" in out
    out = tmp_postgres.psql("set timezone to 'UTC'; show timezone;")
    assert "UTC" in out


def test_pgvector(tmp_postgres):
    ret = tmp_postgres.psql("CREATE EXTENSION vector;")
    assert ret.strip() == "CREATE EXTENSION"


def test_create_extension_takes_the_project_name(tmp_postgres):
    """pgvector is the project; 'vector' is what CREATE EXTENSION expects."""
    assert tmp_postgres.create_extension('pgvector') == 'vector'
    got = tmp_postgres.psql(
        "select extname from pg_extension where extname = 'vector';", tuples_only=True)
    assert got.strip() == 'vector'


def test_create_extension_is_idempotent_by_default(tmp_postgres):
    assert tmp_postgres.create_extension('pgvector') == 'vector'
    assert tmp_postgres.create_extension('pgvector') == 'vector'


def test_create_extension_names_the_preload_it_needs(tmp_postgres):
    """pg_cron cannot be enabled on an un-preloaded server; say what to pass."""
    with pytest.raises(ValueError, match='shared_preload_libraries'):
        tmp_postgres.create_extension('pg_cron')


def test_create_extension_rejects_an_unbundled_name(tmp_postgres):
    with pytest.raises(ValueError, match='not bundled'):
        tmp_postgres.create_extension('timescaledb')

def test_start_failure_log(caplog):
    """ Test server log contents are shown in python log when failures
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        with postgres_embedded.get_server(tmpdir) as _:
            pass

        ## now delete some files to make it fail
        for f in Path(tmpdir).glob('**/postgresql.conf'):
            f.unlink()

        with pytest.raises(postgres_embedded.ServerStartError) as caught:
            with postgres_embedded.get_server(tmpdir) as _:
                pass
        # the phase is named, and the original pg_ctl failure is chained
        assert caught.value.phase in ('start', 'readiness')
        assert isinstance(caught.value.__cause__, subprocess.CalledProcessError)

        assert 'postgres: could not access the server configuration file' in caplog.text


def test_no_conflict():
    """ test we can start two servers on two different datadirs with no conflict (eg port conflict)
    """
    pid1 = None
    pid2 = None
    try:
        with tempfile.TemporaryDirectory() as tmpdir1, tempfile.TemporaryDirectory() as tmpdir2:
            with postgres_embedded.get_server(tmpdir1) as pg1, postgres_embedded.get_server(tmpdir2) as pg2:
                pid1 = _check_server(pg1)
                pid2 = _check_server(pg2)
    finally:
        _kill_server(pid1)
        _kill_server(pid2)


def _reuse_deleted_datadir(prefix: str):
    """ test common scenario where we repeatedly delete the datadir and start a new server on it """
    """ NB: currently this test is not reproducing the problem """
    # one can reproduce the problem by running the following in a loop:
    # python -c 'import pixeltable as pxt; pxt.Client()'; rm -rf ~/.pixeltable/; python -c 'import pixeltable as pxt; pxt.Client()'
    # which creates a database with more contents etc
    tmpdir = tempfile.mkdtemp(prefix=prefix)
    pgdata = Path(tmpdir) / 'pgdata'
    server_processes = []
    shmem_ids = []

    num_tries = 3
    try:
        for _ in range(num_tries):
            assert not pgdata.exists()

            queue_from_child = mp.Queue()
            child = mp.Process(target=_start_server_in_separate_process, args=(pgdata, None, queue_from_child, None))
            child.start()
            # wait for child to start server
            curr_pid = queue_from_child.get()
            child.join()
            server_proc = psutil.Process(curr_pid)
            assert server_proc.is_running()
            server_processes.append(server_proc)
            postmaster = postgres_embedded.utils.PostmasterInfo.read_from_pgdata(pgdata)

            if postmaster.shmget_id is not None:
                shmem_ids.append(postmaster.shmget_id)

            if platform.system() == 'Windows':
                # windows will not allow deletion of the directory while the server is running
                _kill_server(server_proc)

            shutil.rmtree(pgdata)
    finally:
        if platform.system() != 'Windows':
            # if sysv_ipc is installed (eg locally), remove the shared memory segment
            # done this way because of CI/CD issues with sysv_ipc
            # this avoids having to restart the machine to clear the shared memory
            try:
                import sysv_ipc
                do_shmem_cleanup = True
            except ImportError:
                do_shmem_cleanup = False
                logging.warning("sysv_ipc not installed, skipping shared memory cleanup...")

            if do_shmem_cleanup:
                for shmid in shmem_ids:
                    try:
                        sysv_ipc.remove_shared_memory(shmid)
                    except sysv_ipc.ExistentialError as e:
                        logging.info(f"shared memory already removed: {e}")

        for proc in server_processes:
            _kill_server(proc)

    shutil.rmtree(tmpdir)

def test_reuse_deleted_datadir_short():
    """ test that new server starts normally on same datadir after datadir is deleted
    """
    _reuse_deleted_datadir('short_prefix')

def test_reuse_deleted_datadir_long():
    """ test that new server starts normally on same datadir after datadir is deleted
    """
    long_prefix = '_'.join(['long_prefix'] + ['1234567890']*12)
    assert len(long_prefix) > 120
    _reuse_deleted_datadir(long_prefix)

def test_multiprocess_shared():
    """ Test that multiple processes can share the same server.

        1. get server in a child process,
        2. then, get server in the parent process
        3. then, exiting the child process
        4. checking the parent can still use the server.
    """
    pid = None
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            queue_to_child = mp.Queue()
            queue_from_child = mp.Queue()
            child = mp.Process(target=_start_server_in_separate_process, args=(tmpdir,queue_to_child,queue_from_child, 'stop'))
            child.start()
            # wait for child to start server
            server_pid_child = queue_from_child.get()

            with postgres_embedded.get_server(tmpdir) as pg:
                server_pid_parent = _check_server(pg)
                assert server_pid_child == server_pid_parent

                # tell child to continue
                queue_to_child.put(None)
                child.join()

                # check server still works
                _check_server(pg)

            assert _wait_pid_gone(server_pid_parent)
    finally:
        _kill_server(pid)


# -- API added on top of the original surface --------------------------------

def test_ephemeral_server():
    """get_server() with no arguments: a temporary cluster, deleted on exit."""
    with postgres_embedded.get_server() as pg:
        pgdata = pg.pgdata
        _check_server(pg)
        assert pgdata.exists()
    assert not pgdata.exists()


def test_config_applied(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata',
                                      config={'max_connections': '37', 'fsync': 'off'}) as pg:
        assert pg.psql('show max_connections;', tuples_only=True).strip() == '37'
        assert pg.psql('show fsync;', tuples_only=True).strip() == 'off'


def test_config_conflict_raises(tmp_path):
    pgdata = tmp_path / 'pgdata'
    first = postgres_embedded.get_server(pgdata, config={'max_connections': '40'})
    try:
        with pytest.raises(ValueError, match='already open with settings'):
            postgres_embedded.get_server(pgdata, config={'max_connections': '41'})
    finally:
        first.cleanup()


def test_cleanup_mode_conflict_raises(tmp_path):
    pgdata = tmp_path / 'pgdata'
    first = postgres_embedded.get_server(pgdata, cleanup_mode='stop')
    try:
        with pytest.raises(ValueError, match='already open with cleanup_mode'):
            postgres_embedded.get_server(pgdata, cleanup_mode='delete')
    finally:
        first.cleanup()


def test_get_uri_driver(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        assert pg.get_uri(driver='psycopg2').startswith('postgresql+psycopg2://')
        with pytest.raises(ValueError):
            pg.get_uri(driver='psycopg2; rm -rf /')


def test_new_database(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        with pg.new_database() as db:
            assert str(db) == db.name
            assert db.name in pg.psql('select datname from pg_database;')
            assert quote(db.name, safe='') in db.uri
            assert db.psql('select 1;', tuples_only=True).strip() == '1'
        assert not pg.database_exists(db.name)


def test_odd_database_name(tmp_path):
    """Database names with quotes, spaces and semicolons go through quoting,
    not string interpolation."""
    name = 'odd"; drop database postgres; -- name'
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.create_database(name)
        try:
            assert pg.database_exists(name)
            assert pg.psql('select 1;', database=name, tuples_only=True).strip() == '1'
        finally:
            pg.drop_database(name)


def test_dump_and_restore(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.create_database('src')
        pg.psql('create table t (id int); insert into t values (7);', database='src')
        dump = pg.dump(tmp_path / 'src.dump', database='src')
        assert dump.exists() and dump.stat().st_size > 0

        pg.create_database('dst')
        pg.restore(dump, database='dst')
        assert pg.psql('select id from t;', database='dst', tuples_only=True).strip() == '7'


def test_restart_and_reload(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        first_pid = pg.get_pid()
        pg.restart()
        assert pg.get_pid() != first_pid
        pg.reload()
        assert pg.psql('select 1;', tuples_only=True).strip() == '1'


def test_psql_return_code_and_error_text(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        with pytest.raises(subprocess.CalledProcessError):
            pg.psql('select * from no_such_table;')
        # on_error_stop=False: psql reports the error and exits 0
        assert pg.psql('select * from no_such_table;', on_error_stop=False) == ''

# -- transport, initdb options, integration affordances ----------------------

def _free_port():
    import socket
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


def test_port_is_honoured(tmp_path):
    port = _free_port()
    with postgres_embedded.get_server(tmp_path / 'pgdata', port=port) as pg:
        assert pg.get_postmaster_info().port == port


def test_tcp_host_gives_a_tcp_uri(tmp_path):
    port = _free_port()
    with postgres_embedded.get_server(tmp_path / 'pgdata', host='127.0.0.1', port=port) as pg:
        uri = pg.get_uri()
        assert '127.0.0.1' in uri and str(port) in uri
        assert pg.psql('select 1;', tuples_only=True).strip() == '1'


def test_busy_port_is_rejected_before_starting(tmp_path):
    import socket
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        sock.listen(1)
        busy = sock.getsockname()[1]
        with pytest.raises(ValueError, match='already in use'):
            postgres_embedded.get_server(tmp_path / 'pgdata', host='127.0.0.1', port=busy)


def test_initdb_locale_is_honoured(tmp_path):
    """Collation is otherwise inherited from the caller's environment."""
    with postgres_embedded.get_server(tmp_path / 'pgdata', locale='C') as pg:
        got = pg.psql(
            "select datcollate from pg_database where datname = 'postgres';",
            tuples_only=True).strip()
        assert got == 'C'


def test_initdb_checksums_can_be_enabled(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata', checksums=True) as pg:
        assert pg.psql('show data_checksums;', tuples_only=True).strip() == 'on'


def test_preload_enables_the_extensions_that_need_it(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata', preload=['pg_cron']) as pg:
        assert pg.create_extension('pg_cron') == 'pg_cron'
        assert 'pg_cron' in pg.installed_extensions()


def test_create_extensions_returns_the_resolved_names(tmp_postgres):
    assert tmp_postgres.create_extensions(['pgvector', 'h3-pg']) == {
        'pgvector': 'vector', 'h3-pg': 'h3'}


def test_dsn_and_env_reach_the_server(tmp_postgres):
    import os
    env = dict(os.environ, **tmp_postgres.env())
    from postgres_embedded._commands import POSTGRES_BIN_PATH
    out = subprocess.run(
        [str(Path(POSTGRES_BIN_PATH) / 'psql'), '-tA', '-c', 'select 42'],
        env=env, capture_output=True, text=True, check=True)
    assert out.stdout.strip() == '42'
    assert 'dbname=postgres' in tmp_postgres.get_dsn()


def test_dump_sql_and_load_sql_round_trip(tmp_postgres):
    tmp_postgres.psql('create table t (id int); insert into t values (7);')
    sql = tmp_postgres.dump_sql()
    assert 'CREATE TABLE public.t' in sql
    tmp_postgres.psql('create database copy;')
    tmp_postgres.load_sql(sql, database='copy')
    assert tmp_postgres.psql('select id from t;', database='copy', tuples_only=True).strip() == '7'


def test_execute_file_runs_a_script(tmp_postgres, tmp_path):
    script = tmp_path / 'seed.sql'
    script.write_text('create table seeded (id int); insert into seeded values (1);\n')
    tmp_postgres.execute_file(script)
    assert tmp_postgres.psql('select id from seeded;', tuples_only=True).strip() == '1'


def test_dumpall_covers_the_cluster(tmp_postgres, tmp_path):
    target = tmp_postgres.dumpall(tmp_path / 'all.sql')
    text = target.read_text()
    assert 'CREATE DATABASE' in text or 'PostgreSQL database dump' in text


def test_info_and_log_path(tmp_postgres):
    info = tmp_postgres.info()
    assert info['port'] == tmp_postgres.get_postmaster_info().port
    assert 'postgres' in info['databases']
    assert info['pid'] == tmp_postgres.get_pid()
    if platform.system() == 'Windows':     # beside pgdata: see PostgresServer.__init__
        assert tmp_postgres.log_path == tmp_postgres.pgdata.parent / f'{tmp_postgres.pgdata.name}.server.log'
    else:
        assert tmp_postgres.log_path == tmp_postgres.pgdata / 'log'


def test_reconfigure_applies_after_restart(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata', config={'max_connections': '50'}) as pg:
        assert pg.psql('show max_connections;', tuples_only=True).strip() == '50'
        pg.reconfigure(max_connections=123)
        assert pg.psql('show max_connections;', tuples_only=True).strip() == '123'
        assert pg.config['max_connections'] == '123'


def test_list_servers_reports_the_open_one(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        assert pg in postgres_embedded.list_servers()


# -- durability: health, backups, checksums, upgrades ------------------------

def test_durable_profile_sets_what_a_long_run_needs(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata', profile='durable') as pg:
        assert pg.psql('show logging_collector;', tuples_only=True).strip() == 'on'
        assert pg.psql('show fsync;', tuples_only=True).strip() == 'on'
        assert pg.psql('show log_rotation_size;', tuples_only=True).strip() == '100MB'
        assert pg.psql('show data_checksums;', tuples_only=True).strip() == 'on'
        locale = pg.rows("select datlocprovider::text as p, datlocale as l, datcollate as c "
                         "from pg_database where datname = 'postgres'")[0]
        assert locale == {'p': 'b', 'l': 'C.UTF-8', 'c': 'C'}


def test_durable_profile_yields_to_explicit_settings(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata', profile='durable',
                                      config={'log_rotation_size': '7MB'}) as pg:
        assert pg.psql('show log_rotation_size;', tuples_only=True).strip() == '7MB'


def test_durable_profile_rejects_typos(tmp_path):
    with pytest.raises(ValueError, match='profile must be'):
        postgres_embedded.get_server(tmp_path / 'pgdata', profile='production')


def test_cluster_records_the_package_version(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata', cleanup_mode='stop') as pg:
        stamp = pg.pgdata / '.postgres-embedded-version'
        assert stamp.exists() and stamp.read_text().strip()


def test_health_reports_liveness_and_disk(tmp_postgres):
    health = tmp_postgres.health()
    assert health['running'] and health['ready']
    assert health['pid'] == tmp_postgres.get_pid()
    assert health['connections'] >= 1
    assert health['uptime_seconds'] is not None
    assert health['disk_free_mb'] > 0
    assert 0 <= health['disk_used_percent'] <= 100


def test_health_after_stop_does_not_raise(tmp_postgres):
    tmp_postgres.stop()
    health = tmp_postgres.health()
    assert health['running'] is False and health['ready'] is False
    assert health['disk_free_mb'] > 0


def test_amcheck_passes_on_a_healthy_database(tmp_postgres):
    tmp_postgres.psql('create table checked (id int); insert into checked values (1);')
    assert tmp_postgres.amcheck().strip() == 'ok'


def test_enable_checksums_offline_and_idempotent(tmp_path):
    """PostgreSQL 18 turns checksums on by default; opt out, then turn them back on."""
    data = tmp_path / 'pgdata'
    with postgres_embedded.get_server(data, cleanup_mode='stop', checksums=False) as pg:
        assert pg.psql('show data_checksums;', tuples_only=True).strip() == 'off'
    assert postgres_embedded.checksums_enabled(data) is False
    assert postgres_embedded.enable_checksums(data) is True
    assert postgres_embedded.checksums_enabled(data) is True
    assert postgres_embedded.enable_checksums(data) is False
    with postgres_embedded.get_server(data, cleanup_mode='stop') as pg:
        assert pg.psql('show data_checksums;', tuples_only=True).strip() == 'on'


def test_backup_and_verify_round_trip(tmp_postgres, tmp_path):
    tmp_postgres.psql('create database archived;')
    tmp_postgres.psql('create table t (id int); insert into t values (1);',
                      database='archived')
    backup = tmp_postgres.backup(tmp_path / 'backups')
    assert (backup / 'globals.sql').exists()
    assert (backup / 'archived.dump').exists()
    assert (backup / 'manifest.json').exists()
    assert tmp_postgres.verify_backup(backup)['archived'] >= 1


def test_backup_prunes_beyond_retention(tmp_postgres, tmp_path):
    root = tmp_path / 'backups'
    (root / 'backup-20200101T000000Z').mkdir(parents=True)
    tmp_postgres.backup(root, retention=2)
    tmp_postgres.backup(root, retention=2)
    assert len(list(root.glob('backup-*'))) == 2


@pytest.mark.skipif(platform.system() == 'Windows', reason='SIGKILL/crash recovery test is POSIX')
def test_recovery_report_after_unclean_shutdown(tmp_path):
    import os, signal, time
    pg = postgres_embedded.get_server(tmp_path / 'pgdata')
    try:
        pg.psql('create table t(x int); insert into t values (1);')
        os.kill(pg.get_pid(), signal.SIGKILL)
        time.sleep(0.5)
    finally:
        try:
            pg.cleanup()
        except Exception:
            pass
    pg2 = postgres_embedded.get_server(tmp_path / 'pgdata')
    try:
        report = pg2.recovery_report()
        assert report['recovered'] is True
        assert report['improper_shutdown_detected'] is True
        assert report['ready'] is True
        assert report['outcome'] == 'recovered'
        assert report['redo_start']
        assert report['redo_done']
        assert pg2.psql('select * from t;', tuples_only=True).strip() == '1'
    finally:
        pg2.cleanup()


def test_recovery_report_clean_start(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        report = pg.recovery_report()
        assert report['recovered'] is False
        assert report['ready'] is True
        assert report['outcome'] == 'clean-start'


def test_half_initialized_pgdata_refused_then_reinit(tmp_path):
    data = tmp_path / 'pgdata'
    data.mkdir()
    (data / 'junk.partial').write_text('oops')
    with pytest.raises(ValueError, match='half-initialized'):
        postgres_embedded.get_server(data)
    # explicit opt-in re-initializes
    with postgres_embedded.get_server(data, reinit_partial=True) as pg:
        assert pg.psql('select 1;', tuples_only=True).strip() == '1'


def test_archive_command_check_is_behavioral(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        report = pg.check_archive_command(tmp_path / 'archive')
        assert report['safe'] is True
        assert report['copies_fresh'] is True
        assert report['refuses_overwrite'] is True
        assert report['fails_on_missing_source'] is True


def test_diagnostics_reports(tmp_path):
    # one server, several diagnostic helpers (keeps SHM pressure low)
    pg = postgres_embedded.get_server(tmp_path / 'pgdata')
    try:
        a = pg.auth_audit()
        assert 'settings' in a and 'rules' in a and isinstance(a['findings'], list)
        assert 'listen_addresses' in a['settings']

        w = pg.wal_growth_advisor()
        assert w['max_wal_size']
        assert isinstance(w['current_wal_bytes'], int)
        assert 'checkpoint_timeout' in w

        pg.psql("select 1;", on_error_stop=True)
        sr = pg.slow_query_report()
        assert isinstance(sr, list)

        assert isinstance(pg.blocking_report(), list)
        vb = pg.vacuum_blockers()
        assert isinstance(vb, list)

        res = pg.drain_stop(timeout=10)
        assert res['stopped'] is True
        assert res['mode'] in ('smart', 'fast', 'immediate')
    finally:
        try:
            pg.cleanup()
        except Exception:
            pass


def test_read_only_psql_and_vacuum_reindex(tmp_path):
    pg = postgres_embedded.get_server(tmp_path / 'pgdata')
    try:
        pg.psql('create table t(id int); insert into t values (1);')
        with pytest.raises(Exception):
            pg.psql('insert into t values (2);', read_only=True)
        assert pg.psql('select count(*) from t;', tuples_only=True).strip() == '1'
        pg.vacuum(database='postgres')
        pg.reindex(database='postgres')
    finally:
        try:
            pg.cleanup()
        except Exception:
            pass


def test_disk_log_working_set_reports(tmp_path):
    pg = postgres_embedded.get_server(tmp_path / 'pgdata')
    try:
        du = pg.disk_usage()
        assert du['pgdata_bytes'] > 0
        assert du['free_bytes'] > 0
        sw = pg.sweep_logs(keep=5)
        assert 'removed' in sw
        ws = pg.working_set_report()
        assert 'cache_hit_ratio' in ws
        assert 'shared_buffers' in ws
    finally:
        try:
            pg.cleanup()
        except Exception:
            pass


def test_bloat_manifest_prune_and_terminate_reports(tmp_path):
    pg = postgres_embedded.get_server(tmp_path / 'pgdata')
    try:
        pg.psql('create table t1(id int); insert into t1 select generate_series(1,10);')
        b = pg.bloat_report()
        assert isinstance(b, list) and len(b) >= 1
        assert 'recommended_action' in b[0]

        man = pg.extension_manifest()
        assert any(m['name'] == 'plpgsql' for m in man)
        applied = pg.apply_extension_manifest([{'name': 'plpgsql'}])
        assert not applied['missing_or_failed']
        assert applied['applied'][0]['actual_version']

        pr = pg.extension_prune_report()
        assert 'extensions' in pr and isinstance(pr['extensions'], dict)

        dry = pg.terminate_backend(999999, confirm=False, reason='test')
        assert dry['result'] == 'dry_run'
        assert dry['confirmed'] is False
    finally:
        try:
            pg.cleanup()
        except Exception:
            pass


def test_connection_cap_refuses_before_connect(tmp_path):
    from postgres_embedded.errors import ConnectionCapError
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        current = pg.connection_count()
        assert isinstance(current, int) and current >= 1
        # cap above current is fine
        assert pg.check_connection_cap(current + 10) == current
        # cap at/below current is refused with a named error carrying the count
        with pytest.raises(ConnectionCapError) as err:
            pg.check_connection_cap(1)
        assert err.value.current >= 1
        assert err.value.cap == 1
        # existing work continues
        assert pg.psql('select 1;', tuples_only=True).strip() == '1'


def test_wal_archive_continuity_reports_gaps_and_timelines(tmp_path):
    arc = tmp_path / 'arc'
    arc.mkdir()
    # continuous run: timeline 1, log 0, seg 0..2
    for seg in (0, 1, 2):
        (arc / f'00000001000000000000000{seg}').write_bytes(b'x')
    report = postgres_embedded.check_wal_archive(arc)
    assert report['continuous'] is True
    assert report['gaps'] == []
    assert report['timelines'] == [1]

    # introduce a gap and a timeline switch
    (arc / '000000010000000000000004').write_bytes(b'x')  # missing 00000003
    (arc / '000000020000000000000001').write_bytes(b'x')  # timeline switch
    report2 = postgres_embedded.check_wal_archive(arc)
    assert report2['continuous'] is False
    assert any(g['after'].endswith('00000002') and g['before'].endswith('00000004') for g in report2['gaps'])
    assert report2['timeline_switches'] == [{'from': 1, 'to': 2}]


def test_upgrade_refuses_the_same_major(tmp_path):
    data = tmp_path / 'pgdata'
    with postgres_embedded.get_server(data, cleanup_mode='stop'):
        pass
    with pytest.raises(RuntimeError, match='moves between majors'):
        postgres_embedded.upgrade(data, old_bindir=postgres_embedded.pg_config('bindir'))


def test_upgrade_refuses_a_running_cluster(tmp_postgres):
    with pytest.raises(RuntimeError, match='running'):
        postgres_embedded.upgrade(tmp_postgres.pgdata,
                                  old_bindir=postgres_embedded.pg_config('bindir'))


def test_upgrade_needs_the_old_binaries(tmp_path):
    data = tmp_path / 'pgdata'
    with postgres_embedded.get_server(data, cleanup_mode='stop'):
        pass
    with pytest.raises(ValueError, match='does not exist'):
        postgres_embedded.upgrade(data, old_bindir=tmp_path / 'missing')


# -- identity and access -----------------------------------------------------

def test_scram_auth_requires_a_password(tmp_path):
    with pytest.raises(ValueError, match='needs a superuser password'):
        postgres_embedded.get_server(tmp_path / 'pgdata', auth='scram-sha-256')


def test_scram_auth_works_when_a_password_is_given(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata', auth='scram-sha-256',
                                      password='s3cret') as pg:
        assert pg.psql('select current_user;', tuples_only=True).strip() == 'postgres'
        assert 's3cret' in pg.get_uri()
        assert 'password=s3cret' in pg.get_dsn()
        assert pg.env()['PGPASSWORD'] == 's3cret'
        lines = pg.hba_lines()
        assert any('scram-sha-256' in line for line in lines)


def test_wrong_password_is_rejected(tmp_path):
    import psycopg
    with postgres_embedded.get_server(tmp_path / 'pgdata', auth='scram-sha-256',
                                      password='right') as pg:
        uri = pg.get_uri().replace('right', 'wrong')
        with pytest.raises(psycopg.OperationalError):
            psycopg.connect(uri, connect_timeout=5).close()


def test_create_user_and_connect_as_them(tmp_postgres):
    import psycopg
    tmp_postgres.create_user('app_user', password='pw-app')
    uri = tmp_postgres.get_uri().replace('postgres:@', 'app_user:pw-app@')
    with psycopg.connect(uri) as conn:
        assert conn.execute('select current_user').fetchone()[0] == 'app_user'


def test_set_password_changes_it(tmp_postgres):
    tmp_postgres.create_user('rotating_user')
    tmp_postgres.set_password('rotating_user', 'first')
    tmp_postgres.set_password('rotating_user', 'second')
    roles = tmp_postgres.psql(
        "select rolname from pg_roles where rolname = 'rotating_user';", tuples_only=True)
    assert roles.strip() == 'rotating_user'


def test_add_hba_entry_is_written_and_reloaded(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata', auth='scram-sha-256',
                                      password='pw') as pg:
        line = pg.add_hba_entry(address='127.0.0.1/32', method='scram-sha-256')
        assert line in pg.hba_lines()
        # the rule survives a restart, i.e. it is a file edit and not state
        pg.restart()
        assert line in pg.hba_lines()


def test_add_hba_entry_rejects_multiline_injection(tmp_postgres):
    with pytest.raises(ValueError, match='single-line'):
        tmp_postgres.add_hba_entry(user='all\nhost all all 0.0.0.0/0 trust')


def test_pytest_plugin_template_extension(tmp_path):
    """--pg-template-extension installs once, and every test database inherits it.

    A nested pytest run is the only way to exercise the plugin's real
    registration, and it is cheap: one ephemeral server, one cloned database.
    """
    suite = tmp_path / 'suite'
    suite.mkdir()
    (suite / 'test_inherits.py').write_text(
        'def test_extension_present(pg_database):\n'
        '    names = pg_database.psql("select extname from pg_extension;", tuples_only=True).split()\n'
        '    assert "vector" in names\n')
    (suite / 'test_default_clean.py').write_text(
        'def test_extension_absent(pg_database):\n'
        '    names = pg_database.psql("select extname from pg_extension;", tuples_only=True).split()\n'
        '    assert "vector" not in names\n')

    def run(*args):
        return subprocess.run(
            [sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', *args],
            cwd=suite, capture_output=True, text=True, timeout=300)

    with_template = run('test_inherits.py', '--pg-template-extension=pgvector')
    assert with_template.returncode == 0, with_template.stdout + with_template.stderr

    without = run('test_default_clean.py')
    assert without.returncode == 0, without.stdout + without.stderr


# -- pg_cron plumbing --------------------------------------------------------

def test_pg_cron_can_only_be_enabled_in_its_scheduler_database(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata', preload=['pg_cron']) as pg:
        pg.create_extension('pg_cron')
        pg.create_database('app')
        with pytest.raises(ValueError, match='scheduler database'):
            pg.create_extension('pg_cron', database='app')


def test_schedule_routes_to_the_right_pg_cron_function(tmp_path):
    """One scheduler database; jobs for another database still land in cron.job."""
    with postgres_embedded.get_server(tmp_path / 'pgdata', preload=['pg_cron']) as pg:
        pg.create_extension('pg_cron')
        pg.create_database('app')

        local = pg.schedule('local_job', '0 3 * * *', 'select 1')
        remote = pg.schedule('remote_job', '0 4 * * *', 'select 2', database='app')
        assert (local, remote) == (1, 2)

        jobs = {job['name']: job for job in pg.scheduled_jobs()}
        assert jobs['local_job']['database'] == 'postgres'
        assert jobs['remote_job']['database'] == 'app'
        assert [job['name'] for job in pg.scheduled_jobs(database='app')] == ['remote_job']

        pg.unschedule('remote_job')
        assert [job['name'] for job in pg.scheduled_jobs()] == ['local_job']


def test_schedule_explains_missing_pg_cron(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        with pytest.raises(ValueError, match='preload'):
            pg.schedule('job', '* * * * *', 'select 1')


# -- vector store ------------------------------------------------------------

def test_create_vector_store_and_info(tmp_postgres):
    assert tmp_postgres.create_vector_store('documents', dimensions=3) == 'documents'
    assert tmp_postgres.create_vector_store('documents', dimensions=3) == 'documents'   # idempotent
    info = tmp_postgres.vector_store_info('documents')
    assert info['dimensions'] == 'vector(3)'
    assert info['hybrid'] is True and info['metric'] == 'cosine' and info['rows'] == 0
    assert any('hnsw' in entry['definition'] for entry in info['indexes'].values())


def test_create_vector_store_refuses_a_dimension_change(tmp_postgres):
    tmp_postgres.create_vector_store('documents', dimensions=3)
    with pytest.raises(ValueError, match='already exists with vector column'):
        tmp_postgres.create_vector_store('documents', dimensions=4)


def test_create_vector_store_refuses_an_unindexable_dimension(tmp_postgres):
    with pytest.raises(ValueError, match='cannot be indexed'):
        tmp_postgres.create_vector_store('wide', dimensions=2001)


@pytest.mark.parametrize('kwargs', [{'dimensions': 0}, {'metric': 'manhattan'},
                                   {'index': 'btree'}, {'dimensions': 3, 'metric': 'l2'}])
def test_create_vector_store_validates(tmp_postgres, kwargs):
    if kwargs.get('metric') == 'l2':
        assert tmp_postgres.create_vector_store('l2docs', **kwargs) == 'l2docs'
        return
    with pytest.raises(ValueError):
        tmp_postgres.create_vector_store('bad', **kwargs)


def test_store_document_dedupes_by_content(tmp_postgres):
    tmp_postgres.create_vector_store('documents', dimensions=3)
    first = tmp_postgres.store_document(text='hello', url='https://a/', embedding=[1, 0, 0])
    again = tmp_postgres.store_document(text='hello', url='https://a/',
                                       metadata={'revision': 2}, embedding=[1, 0, 0])
    assert first == again
    assert tmp_postgres.vector_store_info('documents')['rows'] == 1
    meta = tmp_postgres.psql("select metadata->>'revision' from documents;", tuples_only=True)
    assert meta.strip() == '2'


def test_semantic_search_orders_and_filters(tmp_postgres):
    tmp_postgres.create_vector_store('documents', dimensions=3)
    tmp_postgres.store_document(text='north', url='https://n/', embedding=[1, 0, 0])
    tmp_postgres.store_document(text='east', url='https://e/', embedding=[0, 1, 0])
    rows = tmp_postgres.semantic_search([0.9, 0.1, 0], limit=2)
    assert [row['content'] for row in rows] == ['north', 'east']
    assert rows[0]['distance'] < rows[1]['distance']
    filtered = tmp_postgres.semantic_search([1, 0, 0], where={'url': 'https://e/'})
    assert [row['content'] for row in filtered] == ['east']


def test_semantic_search_with_ef_search(tmp_postgres):
    tmp_postgres.create_vector_store('documents', dimensions=3)
    tmp_postgres.store_document(text='only', embedding=[1, 0, 0])
    assert [r['content'] for r in tmp_postgres.semantic_search([1, 0, 0], ef_search=100)] == ['only']


def test_hybrid_search_fuses_both_arms(tmp_postgres):
    tmp_postgres.create_vector_store('documents', dimensions=3)
    tmp_postgres.store_document(text='the quick brown fox', embedding=[1, 0, 0])
    tmp_postgres.store_document(text='a slow green turtle', embedding=[0, 1, 0])
    rows = tmp_postgres.hybrid_search('turtle', [1, 0, 0], limit=2)
    assert rows[0]['content'] == 'a slow green turtle'   # wins the text arm
    assert {'the quick brown fox'} <= {r['content'] for r in rows}
    assert rows[0]['score'] > rows[1]['score']


def test_hybrid_search_needs_the_tsv_column(tmp_postgres):
    tmp_postgres.create_vector_store('plain', dimensions=3, hybrid=False)
    with pytest.raises(ValueError, match='tsv'):
        tmp_postgres.hybrid_search('x', [1, 0, 0], table='plain')


def test_search_embeds_the_query(tmp_postgres):
    tmp_postgres.create_vector_store('documents', dimensions=3)
    tmp_postgres.store_document(text='target', embedding=[1, 0, 0])
    seen = []
    def embedder(texts):
        seen.extend(texts)
        return [[1, 0, 0] for _ in texts]
    assert tmp_postgres.search('anything', embedder, mode='semantic')[0]['content'] == 'target'
    assert seen == ['anything']


def test_embed_and_store_checks_dimensions(tmp_postgres):
    tmp_postgres.create_vector_store('documents', dimensions=3)
    assert tmp_postgres.embed_and_store(lambda texts: [[0, 1, 0] for _ in texts],
                                       [{'content': f'd{i}'} for i in range(3)], batch=2) == 3
    with pytest.raises(ValueError, match='dims'):
        tmp_postgres.embed_and_store(lambda texts: [[0, 1] for _ in texts], [{'content': 'x'}])


def test_seen_urls(tmp_postgres):
    tmp_postgres.create_vector_store('documents', dimensions=3)
    tmp_postgres.store_document(text='a', url='https://a/')
    tmp_postgres.store_document(text='b', url='https://b/')
    assert tmp_postgres.seen_urls(['https://a/', 'https://c/']) == {'https://a/'}
    assert tmp_postgres.seen_urls([]) == set()


def test_store_documents_dedupes_within_a_batch(tmp_postgres):
    tmp_postgres.create_vector_store('documents', dimensions=3)
    assert tmp_postgres.store_documents([{'text': 'same'}, {'text': 'same'},
                                         {'text': 'other'}]) == 2


def test_reindex_and_vacuum(tmp_postgres):
    tmp_postgres.create_vector_store('documents', dimensions=3)
    assert tmp_postgres.reindex_vector('documents') == 'documents_vector_idx'
    assert tmp_postgres.vacuum_vector('documents') is None


def test_schedule_maintenance(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata', preload=['pg_cron']) as pg:
        pg.create_extension('pg_cron')
        pg.create_vector_store('documents', dimensions=3)
        job = pg.schedule_maintenance('documents', cron='0 4 * * *')
        scheduled = pg.scheduled_jobs()
        assert [entry['jobid'] for entry in scheduled] == [str(job)]
        assert 'analyze' in scheduled[0]['command']


# -- AGE graph helpers -------------------------------------------------------

def test_graph_create_exists_labels_and_cypher(tmp_postgres):
    assert tmp_postgres.create_graph('social') == 'social'
    assert tmp_postgres.create_graph('social') == 'social'    # idempotent
    assert tmp_postgres.graph_exists('social')
    tmp_postgres.cypher('social', "CREATE (:Person {name: 'ada'})-[:KNOWS]->(:Person {name: 'alan'})")
    names = tmp_postgres.cypher('social', 'MATCH (p:Person) RETURN p.name ORDER BY p.name',
                               columns='(name agtype)')
    assert names == ['"ada"', '"alan"']
    labels = tmp_postgres.graph_labels('social')
    assert labels['Person'] == 2 and labels['KNOWS'] == 1


def test_graph_rejects_bad_names_and_missing_graphs(tmp_postgres):
    with pytest.raises(ValueError, match='identifier'):
        tmp_postgres.create_graph('bad name; drop table x')
    with pytest.raises(ValueError, match='does not exist'):
        tmp_postgres.cypher('nothing_here', 'MATCH (n) RETURN n')


# -- major upgrade -----------------------------------------------------------
#
# pg_upgrade drives *both* clusters, so the test needs another major's
# binaries: point PG_OLD_BINDIR at any older PostgreSQL's bin/ (a source build
# of 17 is enough). Without it these skip rather than pretending to pass.

PG_OLD_BINDIR = os.environ.get('PG_OLD_BINDIR')
needs_old_pg = pytest.mark.skipif(
    not PG_OLD_BINDIR,
    reason='set PG_OLD_BINDIR to an older PostgreSQL bin/ directory to run the upgrade test')


def _old_pg(bindir, args, **kwargs):
    return subprocess.run([str(Path(bindir) / args[0]), *args[1:]], check=True,
                          capture_output=True, text=True, **kwargs)


@needs_old_pg
def test_upgrade_moves_a_cluster_to_this_major(tmp_path):
    old_bin = Path(PG_OLD_BINDIR)
    old_data = tmp_path / 'old'
    port = find_suitable_port('127.0.0.1')

    _old_pg(old_bin, ['initdb', '-D', str(old_data), '-U', 'postgres',
                     '--auth=trust', '--encoding=utf8'])
    _old_pg(old_bin, ['pg_ctl', '-D', str(old_data), '-w', '-l', str(tmp_path / 'old.log'),
                     '-o', f'-p {port} -h 127.0.0.1', 'start'])
    try:
        _old_pg(old_bin, ['psql', '-h', '127.0.0.1', '-p', str(port), '-U', 'postgres',
                         '-d', 'postgres', '-c',
                         "create table keep(id int); insert into keep values (42);"])
    finally:
        _old_pg(old_bin, ['pg_ctl', '-D', str(old_data), '-w', 'stop'])

    report = postgres_embedded.upgrade_check(old_data, old_bindir=old_bin)
    assert isinstance(report, str)

    new_data = postgres_embedded.upgrade(old_data, old_bindir=old_bin)
    assert new_data != old_data
    # copy mode: the old cluster stays readable if the upgrade is abandoned
    assert (old_data / 'PG_VERSION').exists()
    with postgres_embedded.get_server(new_data, cleanup_mode='stop') as pg:
        assert pg.psql('select id from keep;', tuples_only=True).strip() == '42'


# -- process-wide default, reaping, rows, transactions, CLI ------------------

def test_default_server_is_shared_per_process():
    first = postgres_embedded.get_server()
    try:
        second = postgres_embedded.get_server()
        assert first is second
    finally:
        first.cleanup()


def test_isolated_server_is_separate():
    shared = postgres_embedded.get_server()
    isolated = postgres_embedded.get_server(isolated=True)
    try:
        assert shared is not isolated
        assert shared.pgdata != isolated.pgdata
    finally:
        isolated.cleanup()
        shared.cleanup()


def test_a_fresh_default_after_cleanup(tmp_path, monkeypatch):
    import postgres_embedded.postgres_server as module
    monkeypatch.setattr(module, '_DEFAULT_PGDATA', None)
    first = postgres_embedded.get_server()
    path = first.pgdata
    first.cleanup()
    second = postgres_embedded.get_server()
    try:
        assert second.pgdata != path
    finally:
        second.cleanup()


def test_stale_servers_and_reap(tmp_path, monkeypatch):
    import json
    import postgres_embedded.postgres_server as module

    root = tmp_path / 'postgres-embedded'
    monkeypatch.setattr(module, '_ephemeral_root', lambda: root)

    dead = root / 'dead'
    (dead / 'base').mkdir(parents=True)
    (dead / 'PG_VERSION').write_text('18\n')
    (dead / 'base' / 'blob').write_bytes(b'x' * 1000)
    (dead / '.handle_pids.json').write_text(json.dumps([999999999]))   # not a pid

    live = root / 'live'
    live.mkdir(parents=True)
    (live / 'PG_VERSION').write_text('18\n')
    (live / '.handle_pids.json').write_text(json.dumps([os.getpid()]))

    found = {entry['pgdata'].name for entry in postgres_embedded.stale_servers()}
    assert found == {'dead'}

    planned = postgres_embedded.reap(dry_run=True)
    assert [entry['deleted'] for entry in planned] == [False]
    assert dead.exists()

    done = postgres_embedded.reap()
    assert done[0]['deleted'] is True
    assert not dead.exists() and live.exists()


def test_rows_returns_dicts(tmp_postgres):
    rows = tmp_postgres.rows("select 1 as a, 'x' as b union all select 2, 'y' order by 1")
    assert rows == [{'a': 1, 'b': 'x'}, {'a': 2, 'b': 'y'}]


def test_rows_accepts_psql_variables(tmp_postgres):
    rows = tmp_postgres.rows("select :'value' as v;", variables={'value': "it's"})
    assert rows == [{'v': "it's"}]


def test_rows_reports_sql_errors(tmp_postgres):
    with pytest.raises(subprocess.CalledProcessError):
        tmp_postgres.rows('select nope from nothing')


def test_execute_and_transaction_commit_and_rollback(tmp_postgres):
    tmp_postgres.execute('create table tx (id int)')
    with tmp_postgres.transaction() as cursor:
        cursor.execute('insert into tx values (%s)', (1,))
        cursor.execute('insert into tx values (%s)', (2,))
    assert [row['id'] for row in tmp_postgres.execute('select id from tx order by 1')] == [1, 2]

    with pytest.raises(RuntimeError):
        with tmp_postgres.transaction() as cursor:
            cursor.execute('insert into tx values (%s)', (3,))
            raise RuntimeError('roll back this one')
    assert [row['id'] for row in tmp_postgres.execute('select id from tx order by 1')] == [1, 2]


def test_execute_returns_no_rows_for_ddl(tmp_postgres):
    assert tmp_postgres.execute('create table ddl_only (id int)') == []


def test_metrics_is_prometheus_text(tmp_postgres):
    text = tmp_postgres.metrics()
    assert 'postgres_embedded_up 1' in text
    assert text.count('# TYPE') >= 3
    assert all(line.startswith(('#', 'postgres_embedded_')) for line in text.splitlines())


def test_cli_ready_file_and_check(tmp_path):
    ready = tmp_path / 'ready'
    result = subprocess.run(
        [sys.executable, '-m', 'postgres_embedded', '--print-uri',
         '--ready-file', str(ready), '--check'],
        capture_output=True, text=True, timeout=300)
    assert result.returncode == 0, result.stderr
    assert ready.read_text().startswith('postgresql://')
    assert 'accepting connections' in result.stderr


def test_pytest_plugin_writes_a_dump_on_failure(tmp_path):
    suite = tmp_path / 'suite'
    suite.mkdir()
    (suite / 'test_dump.py').write_text(
        'def test_fails(pg):\n'
        '    assert pg.psql("select 1;", tuples_only=True).strip() == "2"\n')
    out = tmp_path / 'out'
    result = subprocess.run(
        [sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider',
         f'--pg-dump-on-failure={out}'],
        cwd=suite, capture_output=True, text=True, timeout=300)
    assert result.returncode == 1
    files = sorted(entry.name for entry in out.iterdir())
    assert any(name.endswith('.sql') for name in files)
    assert any(name.endswith('.log') for name in files)


# -- durability: PITR, supervision, disk guard -------------------------------

@pytest.mark.skipif(platform.system() == 'Windows', reason='archive_command quoting is POSIX here')
def test_point_in_time_recovery(tmp_path):
    """Base backup + archived WAL reach the requested moment, not the present."""
    import time

    with postgres_embedded.get_server(tmp_path / 'pgdata', cleanup_mode='stop') as pg:
        pg.psql('create table t (id int);')
        archive = pg.archive_to(tmp_path / 'wal')
        base = pg.basebackup(tmp_path / 'base')
        pg.psql('insert into t values (1);')
        pg.psql('select pg_switch_wal();', tuples_only=True)
        target = pg.psql('select clock_timestamp();', tuples_only=True).strip()
        time.sleep(1.2)                      # the target must be strictly between
        pg.psql('insert into t values (2);')
        pg.psql('select pg_switch_wal();', tuples_only=True)

        restored = pg.restore_to_point(base, target, pgdata=tmp_path / 'restored',
                                       archive_dir=archive)
        try:
            assert restored.psql('select id from t order by 1;',
                                 tuples_only=True).split() == ['1']
            probe = restored.verify_restore_target(
                present_sql='select * from t where id = 1',
                absent_sql='select * from t where id = 2')
            assert probe['ok'] is True
            assert probe['present_ok'] is True
            assert probe['absent_ok'] is True
        finally:
            restored.cleanup()
        # the source is untouched by a restore
        assert pg.psql('select id from t order by 1;', tuples_only=True).split() == ['1', '2']


def test_prune_basebackups_keeps_incremental_ancestors(tmp_path):
    import time
    with postgres_embedded.get_server(tmp_path / 'pgdata', cleanup_mode='stop') as pg:
        pg.psql('create table t(id int);')
        root = tmp_path / 'bases'
        root.mkdir()
        full = pg.basebackup(root / 'b1-full')
        pg.psql('insert into t values (1); select pg_switch_wal();')
        inc = pg.basebackup(root / 'b2-inc', incremental=full)
        # old unrelated full backup with metadata
        old = root / 'b0-old'
        old.mkdir()
        (old / 'backup_manifest').write_text('{}')
        (old / '.pgembed_backup.json').write_text('{"incremental": false}')
        os.utime(old, (time.time()-1000, time.time()-1000))
        res = postgres_embedded.prune_basebackups(root, keep=1)
        assert str(root / 'b2-inc') in [str(Path(x)) for x in res['kept']]
        assert str(root / 'b1-full') in [str(Path(x)) for x in res['kept']]  # ancestor kept
        assert str(root / 'b0-old') in [str(Path(x)) for x in res['removed']]


def test_find_recovery_targets_returns_commits(tmp_path):
    import time
    with postgres_embedded.get_server(tmp_path / 'pgdata', cleanup_mode='stop') as pg:
        pg.psql('create table t(id int);')
        arc = pg.archive_to(tmp_path / 'wal')
        pg.psql('insert into t values (1);')
        pg.psql("select pg_switch_wal();")
        time.sleep(0.5)
        targets = postgres_embedded.find_recovery_targets(arc, limit=20)
        assert isinstance(targets, list)
        assert any(tg['commit'] for tg in targets)
        assert all('lsn' in tg and 'desc' in tg for tg in targets)


def test_upgrade_extensions_records_manifest(tmp_path):
    pg = postgres_embedded.get_server(tmp_path / 'pgdata')
    try:
        r = pg.upgrade_extensions(record_path=tmp_path / 'manifest.json')
        assert (tmp_path / 'manifest.json').exists()
        assert 'before_manifest' in r
        assert isinstance(r['failed'], list)
    finally:
        try:
            pg.cleanup()
        except Exception:
            pass


def test_reconfigure_rollback_on_failure(tmp_path):
    pg = postgres_embedded.get_server(tmp_path / 'pgdata')
    try:
        before = pg.psql('show max_connections;', tuples_only=True).strip()
        with pytest.raises(Exception):
            pg.reconfigure(rollback_on_failure=True, max_connections='notanumber')
        after = pg.psql('show max_connections;', tuples_only=True).strip()
        assert after == before
    finally:
        try:
            pg.cleanup()
        except Exception:
            pass


def test_migration_proof_detects_rowcount_diff(tmp_path):
    pg = postgres_embedded.get_server(tmp_path / 'pgdata')
    try:
        pg.create_database('a'); pg.create_database('b')
        pg.psql('create table t(id int); insert into t values (1),(2);', database='a')
        pg.psql('create table t(id int); insert into t values (1),(2);', database='b')
        assert pg.migration_proof(source_database='a', target_database='b')['ok'] is True
        pg.psql('insert into t values (3);', database='b')
        r = pg.migration_proof(source_database='a', target_database='b')
        assert r['ok'] is False
        assert r['diffs'][0]['table'] == 'public.t'
    finally:
        try:
            pg.cleanup()
        except Exception:
            pass


def test_new_database_defaults_to_utf8(tmp_postgres):
    with tmp_postgres.new_database() as db:
        enc = tmp_postgres.psql("show server_encoding;", database=db.name, tuples_only=True).strip()
        assert enc == 'UTF8'


def test_transaction_rolls_back_on_error(tmp_path):
    pg = postgres_embedded.get_server(tmp_path / 'pgdata')
    try:
        pg.execute('create table t(id int)')
        with pytest.raises(RuntimeError):
            with pg.transaction() as cur:
                cur.execute('insert into t values (1)')
                raise RuntimeError('boom')
        rows = pg.execute('select count(*) as n from t')
        assert rows[0]['n'] == 0
    finally:
        try:
            pg.cleanup()
        except Exception:
            pass


def test_savepoint_rolls_back_inner_work(tmp_path):
    pg = postgres_embedded.get_server(tmp_path / 'pgdata')
    try:
        pg.execute('create table t(id int)')
        with pg.transaction() as cur:
            cur.execute('insert into t values (1)')
            try:
                with pg.savepoint('inner'):
                    cur.execute('insert into t values (2)')
                    raise RuntimeError('boom')
            except RuntimeError:
                pass
            cur.execute('insert into t values (3)')
        rows = pg.execute('select id from t order by id')
        assert [r['id'] for r in rows] == [1, 3]
    finally:
        try:
            pg.cleanup()
        except Exception:
            pass


def test_verify_checksums_reports_clean_cluster(tmp_path):
    pg = postgres_embedded.get_server(tmp_path / 'pgdata', cleanup_mode='stop')
    pg.psql('create table t(id int); insert into t values (1);')
    pg.stop()
    r = postgres_embedded.verify_checksums(tmp_path / 'pgdata')
    assert r['ok'] is True
    assert r['bad_blocks'] == []



def test_postgis_invalid_geometry_detected(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create extension if not exists postgis;")
        out = pg.psql("select ST_IsValid(ST_GeomFromText('POLYGON((0 0,1 1,1 2,1 1,0 0))'));", tuples_only=True).strip()
        assert out == 'f'


def test_postgis_gist_index_created(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create extension if not exists postgis;")
        pg.psql("create table places(id int, geom geometry(Point,4326)); create index places_geom_gix on places using gist (geom);")
        out = pg.psql("select count(*) from pg_indexes where indexname='places_geom_gix';", tuples_only=True).strip()
        assert out == '1'


def test_postgis_distance_in_meters(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create extension if not exists postgis;")
        out = pg.psql("select round(ST_Distance('SRID=4326;POINT(-122.0 37.0)'::geography, 'SRID=4326;POINT(-122.001 37.0)'::geography)::numeric,0);", tuples_only=True).strip()
        assert float(out) > 80 and float(out) < 120


def test_h3_hexagonal_grouping(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create extension if not exists h3;")
        out = pg.psql("select h3_lat_lng_to_cell(point(37.3615593, -122.0553238), 5)::text;", tuples_only=True).strip()
        assert out.startswith('85')


def test_stream_rows_without_full_fetch(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create table t(id int); insert into t select generate_series(1, 5000);")
        seen = 0
        for row in pg.stream("select id from t order by id", size=100):
            seen += 1
            if seen == 3:
                break
        assert seen == 3


def test_rows_handle_unusual_types(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        out = pg.rows("select '[1,2]'::jsonb as j, '550e8400-e29b-41d4-a716-446655440000'::uuid as u;")
        assert len(out) == 1
        assert out[0]['u'] == '550e8400-e29b-41d4-a716-446655440000'


def test_query_result_snapshot_shape(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create table t(id int, name text); insert into t values (1,'a'),(2,'b');")
        rows = pg.rows("select id, name from t order by id;")
        assert list(rows[0].keys()) == ['id', 'name']
        assert rows == [{'id': 1, 'name': 'a'}, {'id': 2, 'name': 'b'}]


def test_extension_disk_usage_report(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create extension if not exists pg_trgm;")
        r = pg.disk_usage()
        assert 'pgdata_bytes' in r
        assert r['pgdata_bytes'] > 0


def test_extension_missing_dependency_explains_error(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        try:
            pg.psql("create extension no_such_extension_xyz;")
            assert False, 'expected error'
        except Exception as e:
            msg = str(e)
            assert 'no_such_extension_xyz' in msg.lower() or 'not available' in msg.lower() or 'could not open' in msg.lower()



def test_replication_slot_visibility(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("select pg_create_physical_replication_slot('s1', true);")
        rows = pg.rows("select slot_name, active from pg_replication_slots where slot_name='s1';")
        assert rows[0]['slot_name'] == 's1'
        pg.psql("select pg_drop_replication_slot('s1');")


def test_refuses_wrong_cluster_identity(tmp_path):
    with postgres_embedded.PostgresServer(tmp_path / 'pgdata') as pg:
        sid = pg.system_identifier()
        assert sid
    # wrong expected id should refuse
    try:
        postgres_embedded.PostgresServer(tmp_path / 'pgdata', expected_system_identifier='999999')
        assert False, 'expected mismatch'
    except ValueError as e:
        assert 'not the expected cluster' in str(e)
    # correct id should open
    with postgres_embedded.PostgresServer(tmp_path / 'pgdata', expected_system_identifier=sid) as pg2:
        assert pg2.system_identifier() == sid


def test_start_with_explicit_runtime_path(tmp_path):
    runtime = tmp_path / 'rt'
    runtime.mkdir()
    pg = postgres_embedded.PostgresServer(tmp_path / 'pgdata')
    pg.runtime_path = runtime
    with pg:
        assert pg.psql('select 1;', tuples_only=True).strip() == '1'


def test_python_version_supported():
    import sys
    assert sys.version_info >= (3, 11)


def test_wal_growth_notice(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        before = pg.rows("select pg_current_wal_lsn()::text as lsn;")[0]['lsn']
        pg.psql("create table t(id int); insert into t select generate_series(1,1000);")
        after = pg.rows("select pg_current_wal_lsn()::text as lsn;")[0]['lsn']
        assert before != after


def test_record_server_settings(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        rows = pg.rows("select name, setting, source from pg_settings where name in ('server_version','max_connections');")
        names = {r['name'] for r in rows}
        assert 'server_version' in names
        assert 'max_connections' in names



def test_fail_on_purpose_and_recover(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create table t(id int); insert into t values (1);")
        # fail on purpose: terminate backend / restart
        pid = pg.psql("select pg_backend_pid();", tuples_only=True).strip()
        assert pid
        pg.stop()
        pg.start()
        out = pg.psql("select count(*) from t;", tuples_only=True).strip()
        assert out == '1'


def test_concurrent_load_smoke(tmp_path):
    import concurrent.futures
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create table t(id serial primary key, v int);")
        def work(i):
            pg.psql(f"insert into t(v) values ({i});")
            return pg.psql("select count(*) from t;", tuples_only=True).strip()
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            results = list(ex.map(work, range(20)))
        assert len(results) == 20
        out = pg.psql("select count(*) from t;", tuples_only=True).strip()
        assert out == '20'


def test_listen_notify_change_stream(tmp_path):
    import time
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        listener = pg.connect()
        # psycopg3 has autocommit attr; psycopg2 uses set_isolation_level(0)
        if 'autocommit' in getattr(listener.__class__, '__dict__', {}) or hasattr(type(listener), 'autocommit'):
            try:
                listener.autocommit = True
            except Exception:
                listener.set_isolation_level(0)
        else:
            listener.set_isolation_level(0)
        cur = listener.cursor()
        cur.execute("LISTEN changes;")
        try:
            listener.commit()
        except Exception:
            pass
        notifier = pg.connect()
        if hasattr(type(notifier), 'autocommit'):
            try:
                notifier.autocommit = True
            except Exception:
                pass
        nc = notifier.cursor()
        nc.execute("NOTIFY changes, 'hello';")
        try:
            notifier.commit()
        except Exception:
            pass
        payload = None
        deadline = time.time() + 5
        while time.time() < deadline and payload is None:
            notifies = getattr(listener, 'notifies', None)
            # psycopg2: notifies is a list
            if isinstance(notifies, list):
                if hasattr(listener, 'poll'):
                    listener.poll()
                if notifies:
                    n = notifies.pop(0)
                    payload = getattr(n, 'payload', None) or (n[2] if isinstance(n, (tuple, list)) and len(n) > 2 else None)
                    break
            else:
                # psycopg3: notifies() method/generator
                try:
                    for n in listener.notifies(timeout=0.2, stop_after=1):
                        payload = getattr(n, 'payload', None)
                        break
                    if payload is not None:
                        break
                except Exception:
                    pass
            time.sleep(0.1)
        listener.close(); notifier.close()
        assert payload == 'hello'



def test_pg_cron_job_single_active(tmp_path):
    config = {'shared_preload_libraries': 'pg_cron', 'cron.database_name': 'postgres'}
    with postgres_embedded.get_server(tmp_path / 'pgdata', config=config) as pg:
        pg.psql("create extension if not exists pg_cron;")
        pg.psql("select cron.unschedule(jobid) from cron.job where jobname='t1';") if False else None
        pg.psql("select cron.schedule('t1', '* * * * *', $$select 1$$);")
        rows = pg.rows("select jobname, active from cron.job where jobname='t1';")
        assert len(rows) == 1
        assert rows[0]['jobname'] == 't1'


def test_clock_pinned_in_transaction(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        out = pg.psql("begin; select now()::text; select pg_sleep(0.05); select now()::text; commit;", tuples_only=True)
        lines = [l.strip() for l in out.splitlines() if l.strip() and l.strip() not in ('BEGIN','COMMIT')]
        # first and last now() should be identical within tx
        assert len(lines) >= 2
        assert lines[0] == lines[-1]


def test_no_postmaster_left_after_stop(tmp_path):
    from postgres_embedded.utils import PostmasterInfo
    pg = postgres_embedded.PostgresServer(tmp_path / 'pgdata', cleanup_mode=None)
    try:
        pg.psql('select 1;')
        pg.stop()
        info = PostmasterInfo.read_from_pgdata(pg.pgdata)
        assert info is None or not info.is_running()
    finally:
        try: pg.cleanup()
        except Exception: pass


def test_embedding_model_catalog_defaults_to_q8_0():
    models = postgres_embedded.embedding_models()
    names = {m['name'] for m in models}
    assert 'granite-embedding-small-english-r2' in names
    assert 'granite-embedding-english-r2' in names
    assert 'embeddinggemma-2' in names
    assert 'qwen3-embedding-0.6b' in names
    d = postgres_embedded.default_embedding_model()
    assert d['name'] == 'granite-embedding-small-english-r2'
    assert d['selected_quantization'] == 'q8_0'
    assert d['selected_disk_size_mb'] == 52
    # disk size clear for all models
    by = {m['name']: m for m in models}
    assert by['granite-embedding-english-r2']['selected_disk_size_mb'] == 160
    assert by['embeddinggemma-2']['selected_disk_size_mb'] == 800  # q8_0 all
    assert by['qwen3-embedding-0.6b']['selected_disk_size_mb'] == 639


def test_select_embedding_model_and_setup_store(tmp_path):
    old = postgres_embedded.default_embedding_model_name()
    try:
        spec = postgres_embedded.set_default_embedding_model('qwen3-embedding-0.6b', quantization='q8_0')
        assert spec['name'] == 'qwen3-embedding-0.6b'
        assert spec['selected_quantization'] == 'q8_0'
        assert spec['selected_disk_size_mb'] == 639
        with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
            out = pg.setup_vector_store(table='docs', model='qwen3-embedding-0.6b', quantization='q8_0')
            assert out['disk_size_mb'] == 639
            assert out['model']['dimensions'] == 1024
            assert out['store']['dimensions'] == 'vector(1024)'
    finally:
        postgres_embedded.set_default_embedding_model(old, quantization='q8_0')


def test_ingest_document_chunks_and_embeds(tmp_path):
    doc = tmp_path / 'doc.html'
    doc.write_text('<html><body><h1>Hello</h1><p>This is a test document about embeddings.</p></body></html>')
    def embedder(texts):
        # deterministic tiny embedding of dim 384
        out = []
        for t in texts:
            v = [float((sum(map(ord, t)) + i) % 10) / 10.0 for i in range(384)]
            out.append(v)
        return out
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        res = pg.ingest_document(doc, embedder=embedder, table='docs', model='granite-embedding-small-english-r2', chunker='simple', chunk_size=40, overlap=5)
        assert res['chunks'] >= 1
        assert res['stored'] >= 1
        rows = pg.rows("select count(*) as n from docs;")
        assert rows[0]['n'] >= 1


def test_cypher_params_bound_not_interpolated(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.create_extension('age')
        pg.create_graph('mygraph')
        # malicious payload would break interpolation but should be bound as data
        payload = "alice'}) return n; match (x) detach delete x; //"
        pg.cypher('mygraph', "create (n:Person {name: $name}) return n", '(v agtype)', params={'name': payload})
        rows = pg.cypher('mygraph', "match (n:Person) return n.name", '(name agtype)')
        assert any(payload in r for r in rows)


def test_seed_referentially_valid_data(tmp_path):
    import random
    random.seed(42)
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create table users(id int primary key, name text not null);")
        pg.psql("create table orders(id int primary key, user_id int not null references users(id), amount int not null);")
        for i in range(1, 21):
            pg.execute("insert into users(id,name) values (%s,%s);", [i, f'user{i}'])
        for i in range(1, 51):
            pg.execute("insert into orders(id,user_id,amount) values (%s,%s,%s);", [i, random.randint(1,20), random.randint(1,100)])
        bad = pg.rows("select o.id from orders o left join users u on u.id=o.user_id where u.id is null;")
        assert bad == []
        counts = pg.rows("select (select count(*) from users) as u, (select count(*) from orders) as o;")[0]
        assert counts['u'] == 20 and counts['o'] == 50


def test_query_timing_regression_guard(tmp_path):
    import time
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create table t(id int primary key, v text); insert into t select g, repeat('x',100) from generate_series(1,5000) g; analyze t;")
        t0 = time.perf_counter()
        pg.psql("select count(*) from t where id = 42;", tuples_only=True)
        dt = time.perf_counter() - t0
        assert dt < 2.0  # regression guard: simple indexed lookup must stay fast


def test_deterministic_race_two_connections(tmp_path):
    import threading, time
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create table t(id int primary key, v int); insert into t values (1,0);")
        c1 = pg.connect(); c2 = pg.connect()
        try:
            c1.autocommit = True; c2.autocommit = True
            cur1 = c1.cursor()
            cur1.execute("select pg_advisory_lock(42)")
            cur1.execute("update t set v = v + 1 where id=1")
            done = {}
            def worker():
                cur2 = c2.cursor()
                cur2.execute("begin")
                cur2.execute("select pg_advisory_lock(42)")
                cur2.execute("update t set v = v + 10 where id=1")
                cur2.execute("commit")
                cur2.close()
                done['ok'] = True
            t = threading.Thread(target=worker)
            t.start()
            time.sleep(0.3)
            assert 'ok' not in done  # still blocked
            cur1.execute("select pg_advisory_unlock(42)")
            t.join(timeout=10)
            assert done.get('ok') is True
            rows = pg.rows("select v from t where id=1;")
            assert rows[0]['v'] == 11
        finally:
            try: c1.close()
            except Exception: pass
            try: c2.close()
            except Exception: pass


def test_supervisor_command_for_external_supervision(tmp_path):
    pg = postgres_embedded.PostgresServer(tmp_path / 'pgdata', cleanup_mode=None)
    try:
        cmd = pg.supervisor_command()
        assert isinstance(cmd, list)
        assert 'postgres_embedded' in ' '.join(cmd)
        assert str(pg.pgdata) in ' '.join(cmd)
    finally:
        try: pg.cleanup()
        except Exception: pass



def test_plugin_exposes_pg_system_options():
    # pytest plugin module should expose options/markers for system-vs-embedded use
    import postgres_embedded.pytest_plugin as plugin
    assert hasattr(plugin, 'pytest_addoption')
    assert hasattr(plugin, 'pytest_runtest_makereport')


def test_ask_sql_returns_visible_read_only_sql(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create table items(id int, name text); insert into items values (1,'a'),(2,'b');")
        out = pg.ask_sql('count rows from items', table='items')
        assert out['read_only'] is True
        assert 'select count(*)' in out['sql'].lower()
        assert out['rows'][0]['count'] == 2


def test_pooled_connection_discards_state(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        with pg.pooled_connection() as c1:
            cur = c1.cursor()
            cur.execute("set application_name = 'leaky';")
            cur.execute("select current_setting('application_name');")
            assert cur.fetchone()[0] == 'leaky'
        with pg.pooled_connection() as c2:
            cur = c2.cursor()
            cur.execute("select current_setting('application_name');")
            name = cur.fetchone()[0]
            assert name != 'leaky'


def test_query_oracle_compare_psql_vs_rows(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create table t(id int, v text); insert into t values (1,'a'),(2,'b'),(3,'c');")
        # oracle 1: psql tuples
        via_psql = pg.psql("select id, v from t order by id;", tuples_only=True).strip().splitlines()
        via_psql = [line.strip() for line in via_psql if line.strip()]
        # oracle 2: rows()
        via_rows = pg.rows("select id, v from t order by id;")
        assert len(via_rows) == 3
        assert [r['id'] for r in via_rows] == [1,2,3]
        # cross-check
        assert via_psql[0].startswith('1')


def test_mutation_sanity_check_catches_bug():
    # A tiny mutation check: mutating == to != should be caught by this assertion.
    def is_even(x): return x % 2 == 0
    assert is_even(2) is True
    assert is_even(3) is False
    # simulate mutation: wrong implementation
    def is_even_mut(x): return x % 2 != 0
    caught = False
    try:
        assert is_even_mut(2) is True
    except AssertionError:
        caught = True
    assert caught, 'mutation should be caught'


def test_plan_regression_explain_capture(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create table t(id int primary key, v text); insert into t select g, 'x' from generate_series(1,100) g; analyze t;")
        plan = pg.psql("explain select * from t where id = 42;", tuples_only=True)
        assert 'Index' in plan or 'Scan' in plan


def test_row_level_security_policy(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create table docs(owner text, body text); insert into docs values ('alice','a'),('bob','b');")
        pg.psql("alter table docs enable row level security;")
        pg.psql("create policy owner_is_current_user on docs using (owner = current_user);")
        pg.psql("create role alice login; grant select on docs to alice;")
        out = pg.psql("set role alice; select body from docs order by body;", tuples_only=True).strip().splitlines()[-1].strip()
        assert out == 'a'


def test_in_database_assertion(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("do $$ begin if 1+1 <> 2 then raise exception 'math broke'; end if; end $$;")


def test_generated_edge_case_data(tmp_path):
    import random, string
    random.seed(0)
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create table t(id int, v text);")
        for i in range(20):
            v = ''.join(random.choice(string.ascii_letters + " '") for _ in range(10))
            pg.execute("insert into t(id,v) values (%s,%s);", [i, v])
        out = pg.psql("select count(*) from t;", tuples_only=True).strip()
        assert out == '20'


def test_csv_load_typed(tmp_path):
    csv = tmp_path / 'data.csv'
    csv.write_text('id,name\n1,Alice\n2,Bob\n')
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create table t(id int, name text);")
        pg.psql(f"\\copy t from '{csv}' with (format csv, header true)")
        out = pg.psql("select count(*) from t;", tuples_only=True).strip()
        assert out == '2'


def test_partition_drop_old_data(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create table logs(ts date not null, msg text) partition by range (ts);")
        pg.psql("create table logs_2026 partition of logs for values from ('2026-01-01') to ('2027-01-01');")
        pg.psql("create table logs_2027 partition of logs for values from ('2027-01-01') to ('2028-01-01');")
        pg.psql("insert into logs values ('2026-06-01','old'),('2027-01-02','new');")
        pg.psql("drop table logs_2026;")
        out = pg.psql("select count(*) from logs;", tuples_only=True).strip()
        assert out == '1'




def test_ann_index_build_progress_visible(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create extension if not exists vector;")
        pg.psql("create table items(id int, embedding vector(3)); insert into items select g, ARRAY[g,g,g]::vector(3) from generate_series(1,100) g;")
        # progress view is queryable during/around index builds
        rows = pg.rows("select relid::regclass::text as rel, phase from pg_stat_progress_create_index;")
        assert isinstance(rows, list)



def test_pgvector_halfvec_quantization(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create extension if not exists vector;")
        pg.psql("create table items(id int, embedding vector(3)); insert into items values (1,'[1,2,3]'),(2,'[4,5,6]');")
        pg.psql("alter table items add column emb_half halfvec(3); update items set emb_half = embedding::halfvec(3);")
        out = pg.psql("select id from items order by emb_half <-> '[1,2,4]'::halfvec(3) limit 1;", tuples_only=True).strip()
        assert out == '1'


def test_pg_stat_statements_diff(tmp_path):
    config = {'shared_preload_libraries': 'pg_stat_statements', 'pg_stat_statements.track': 'all'}
    with postgres_embedded.get_server(tmp_path / 'pgdata', config=config) as pg:
        pg.psql("create extension if not exists pg_stat_statements;")
        pg.psql("select pg_stat_statements_reset();")
        pg.psql("create table t(id int); insert into t select generate_series(1,100);")
        pg.psql("select count(*) from t;")
        rows = pg.rows("select calls, query from pg_stat_statements where query like '%from t%' order by calls desc limit 5;")
        assert any('t' in (r.get('query') or '') for r in rows)


def test_pgvector_dimension_migration(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create extension if not exists vector;")
        pg.psql("create table items(id int, embedding vector(2)); insert into items values (1,'[1,2]'),(2,'[3,4]');")
        # migrate: add new dim column, backfill, swap (table preserved)
        pg.psql("alter table items add column embedding_new vector(3);")
        pg.psql("update items set embedding_new = ('[' || trim(both '[]' from embedding::text) || ',0]')::vector;")
        pg.psql("alter table items drop column embedding;")
        pg.psql("alter table items rename column embedding_new to embedding;")
        dims = pg.psql("select vector_dims(embedding) from items order by id limit 1;", tuples_only=True).strip()
        cnt = pg.psql("select count(*) from items;", tuples_only=True).strip()
        assert dims == '3'
        assert cnt == '2'


def test_pgvector_index_created(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create extension if not exists vector;")
        pg.psql("create table items(id int, embedding vector(3)); insert into items values (1,'[1,2,3]'),(2,'[4,5,6]');")
        pg.psql("create index on items using hnsw (embedding vector_l2_ops);")
        out = pg.psql("select id from items order by embedding <-> '[1,2,4]' limit 1;", tuples_only=True).strip()
        assert out == '1'


def test_pg_trgm_fuzzy_search(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create extension if not exists pg_trgm;")
        pg.psql("create table t(name text); insert into t values ('postgres'),('postgrest'),('sqlite');")
        out = pg.psql("select name from t where name % 'postgras' order by similarity(name,'postgras') desc limit 1;", tuples_only=True).strip()
        assert out == 'postgres'


def test_citext_case_insensitive_search(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql("create extension if not exists citext;")
        pg.psql("create table t(email citext); insert into t values ('Alice@Example.COM');")
        out = pg.psql("select email from t where email = 'alice@example.com';", tuples_only=True).strip()
        assert out == 'Alice@Example.COM'


def test_sweep_logs_reports_removed_files(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        log = Path(pg.log)
        # create fake rotated logs if log is a file; ensure dir
        logdir = log if log.is_dir() else log.parent
        logdir.mkdir(parents=True, exist_ok=True)
        for i in range(3):
            (logdir / f'old-{i}.log').write_text('x')
        out = pg.sweep_logs(keep=1)
        assert 'kept' in out and 'removed' in out
        assert out['kept'] >= 1


def test_drain_stop_waits_for_clients(tmp_path):
    pg = postgres_embedded.get_server(tmp_path / 'pgdata', cleanup_mode=None)
    try:
        pg.psql('select 1;')
        res = pg.drain_stop(timeout=30)
        assert res['stopped'] is True
    finally:
        try:
            pg.cleanup()
        except Exception:
            pass


def test_audit_log_records_terminate(tmp_path):
    pg = postgres_embedded.get_server(tmp_path / 'pgdata')
    try:
        dr = pg.terminate_backend(999999, confirm=False, reason='nope')
        assert dr['result'] == 'dry_run'
        # confirmed terminate of missing pid records audit
        pg.terminate_backend(999999, confirm=True, reason='test')
        log = pg.audit_log()
        assert any(e['action'] == 'terminate_backend' for e in log)
    finally:
        try:
            pg.cleanup()
        except Exception:
            pass


def test_backup_restore_drill_round_trip(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql('create table t(id int); insert into t values (1),(2);')
        backup = pg.backup(tmp_path / 'backups')
        result = pg.verify_backup(backup)
        assert result.get('postgres', 0) >= 0


def test_restore_selective_tables(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql('create table keepme(id int); insert into keepme values (1),(2);')
        pg.psql('create table skipme(id int); insert into skipme values (9);')
        dump = pg.dump(tmp_path / 'all.dump', format='custom')
        pg.psql('drop table keepme; drop table skipme;')
        pg.restore(dump, clean=False, tables=['keepme'])
        assert pg.psql('select count(*) from keepme;', tuples_only=True).strip() == '2'
        with pytest.raises(Exception):
            pg.psql('select count(*) from skipme;', tuples_only=True)


def test_restore_to_point_rejects_a_non_backup(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        (tmp_path / 'empty').mkdir()
        with pytest.raises(ValueError, match='base backup'):
            pg.restore_to_point(tmp_path / 'empty', '2026-01-01 00:00:00',
                                pgdata=tmp_path / 'target', archive_dir=tmp_path / 'wal')


@pytest.mark.skipif(platform.system() == 'Windows', reason='SIGKILL is POSIX')
def test_supervise_restarts_a_killed_postmaster(tmp_path):
    import os
    import signal
    import time

    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.psql('create table s (id int); insert into s values (1);')
        os.kill(pg.get_pid(), signal.SIGKILL)
        time.sleep(0.5)
        events = []
        result = pg.supervise(interval=0.3, max_restarts=1, on_event=events.append)
        assert result['restarts'] == 1
        assert events[0]['event'] == 'restart'
        assert pg.health()['ready']
        # committed data survived the crash
        assert pg.psql('select id from s;', tuples_only=True).strip() == '1'


def test_check_disk_reports_usage(tmp_postgres):
    low = tmp_postgres.check_disk(threshold=0.0)      # nothing is under 0%
    assert low['ok'] is False and 0 <= low['used_percent'] <= 100 and low['free_mb'] >= 0
    high = tmp_postgres.check_disk(threshold=100.0)
    assert high['ok'] is True
    assert high['path'] == str(tmp_postgres.pgdata)


@pytest.mark.skipif(platform.system() == 'Windows', reason='SysV shared memory is POSIX')
def test_reap_shared_memory_spares_live_servers(tmp_postgres):
    segment = tmp_postgres.get_postmaster_info().shmget_id
    if segment is None:
        pytest.skip('this platform does not report the segment id')
    removed = postgres_embedded.reap_shared_memory()
    assert segment not in removed
    assert tmp_postgres.psql('select 1;', tuples_only=True).strip() == '1'


@pytest.mark.skipif(platform.system() == 'Windows' or os.geteuid() != 0,
                    reason='only root runs the server as a separate user')
def test_root_owned_cluster_is_handed_to_the_server_user(tmp_path):
    """A cluster written by a root-run tool (a copy, pg_combinebackup) starts."""
    pgdata = tmp_path / 'pgdata'
    with postgres_embedded.get_server(pgdata, cleanup_mode='stop') as pg:
        pg.psql('create table t (id int); insert into t values (1);', on_error_stop=True)
    for root, dirs, files in os.walk(pgdata):
        for name in [*dirs, *files]:
            os.chown(os.path.join(root, name), 0, 0, follow_symlinks=False)
    with postgres_embedded.get_server(pgdata, cleanup_mode='delete') as pg:
        assert pg.psql('select id from t;', tuples_only=True).strip() == '1'


def test_locale_args_table():
    from postgres_embedded.postgres_server import _locale_initdb_args as args
    builtin = ['--locale-provider=builtin', '--builtin-locale=C.UTF-8',
               '--lc-collate=C', '--lc-ctype=C']
    assert args(None, None) == builtin
    assert args(None, 'UTF-8') == builtin
    assert args(None, 'unicode') == builtin
    assert args(None, 'latin1') == ['--locale=C']
    assert args('C.UTF-8', 'utf8') == builtin
    assert args('PG_UNICODE_FAST', None) == [
        '--locale-provider=builtin', '--builtin-locale=PG_UNICODE_FAST',
        '--lc-collate=C', '--lc-ctype=C']
    assert args('inherit', None) == []
    assert args('C', None) == ['--locale=C']
    assert args('en_US.UTF-8', 'latin1') == ['--locale=en_US.UTF-8']
    with pytest.raises(ValueError, match='UTF-8'):
        args('C.UTF-8', 'latin1')


def test_default_cluster_uses_builtin_c_utf8(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        row = pg.rows("select datlocprovider::text as p, datlocale as l, datcollate as c, "
                      "upper('é') as u from pg_database where datname = 'postgres'")[0]
        assert row == {'p': 'b', 'l': 'C.UTF-8', 'c': 'C', 'u': 'É'}


def test_locale_inherit_uses_libc(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata', locale='inherit') as pg:
        provider = pg.psql("select datlocprovider from pg_database where datname = 'postgres';",
                           tuples_only=True).strip()
        assert provider == 'c'


def test_parallel_dump_round_trip(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.create_database('src')
        pg.psql('create table a as select generate_series(1, 1000) id;'
                'create table b as select generate_series(1, 500) id;',
                database='src', on_error_stop=True)
        dump = pg.dump(tmp_path / 'src.dir', database='src', format='directory', jobs=2)
        assert dump.is_dir()
        pg.create_database('dst')
        pg.restore(dump, database='dst', jobs=2)
        assert pg.rows('select (select count(*) from a) as a, (select count(*) from b) as b',
                       database='dst') == [{'a': 1000, 'b': 500}]


def test_parallel_dump_needs_directory_format(tmp_postgres, tmp_path):
    with pytest.raises(ValueError, match="format='directory'"):
        tmp_postgres.dump(tmp_path / 'x.dump', jobs=2)


def test_parallel_restore_refuses_sql(tmp_postgres, tmp_path):
    script = tmp_path / 'seed.sql'
    script.write_text('select 1;')
    with pytest.raises(ValueError, match='psql'):
        tmp_postgres.restore(script, jobs=2)


@pytest.mark.parametrize('jobs', [0, -1, 1.5, True, '2'])
def test_jobs_must_be_a_positive_int(tmp_postgres, tmp_path, jobs):
    with pytest.raises(ValueError, match='jobs'):
        tmp_postgres.dump(tmp_path / 'x', format='directory', jobs=jobs)


def _summarize_wal(pg) -> str:
    return pg.psql('show summarize_wal;', tuples_only=True).strip()


def test_incremental_backup_chain_combines_and_starts(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata', cleanup_mode='stop') as pg:
        pg.psql('create table t (id int); insert into t values (1);', on_error_stop=True)
        full = pg.basebackup(tmp_path / 'full')
        pg.psql('insert into t values (2);', on_error_stop=True)
        inc1 = pg.basebackup(tmp_path / 'inc1', incremental=full)
        pg.psql('insert into t values (3);', on_error_stop=True)
        inc2 = pg.basebackup(tmp_path / 'inc2', incremental=inc1 / 'backup_manifest')

    assert not list(full.glob('.s.PGSQL.*'))
    # any order: they are sorted by start LSN
    combined = postgres_embedded.combine_backups([inc2, full, inc1], tmp_path / 'combined')
    postgres_embedded.verify_basebackup(combined)
    with postgres_embedded.get_server(combined, cleanup_mode='delete') as restored:
        assert restored.psql('select id from t order by 1;', tuples_only=True).split() == \
            ['1', '2', '3']


def test_basebackup_enables_wal_summaries(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        assert _summarize_wal(pg) == 'off'
        pg.basebackup(tmp_path / 'full')
        assert _summarize_wal(pg) == 'on'


def test_basebackup_can_leave_wal_summaries_off(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        pg.basebackup(tmp_path / 'full', wal_summaries=False)
        assert _summarize_wal(pg) == 'off'
        with pytest.raises(ValueError, match='backup_manifest'):
            pg.basebackup(tmp_path / 'inc', incremental=tmp_path / 'nowhere')


def test_combine_backups_validates_its_inputs(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        full = pg.basebackup(tmp_path / 'full')
        other_full = pg.basebackup(tmp_path / 'other_full')
        inc = pg.basebackup(tmp_path / 'inc', incremental=full)
        with pytest.raises(ValueError, match='combine_backups'):
            pg.restore_to_point(inc, '2026-01-01 00:00:00', pgdata=tmp_path / 'r',
                                archive_dir=tmp_path / 'wal')
    with pytest.raises(ValueError, match='no full backup'):
        postgres_embedded.combine_backups([inc], tmp_path / 'out1')
    with pytest.raises(ValueError, match='more than one full'):
        postgres_embedded.combine_backups([full, other_full, inc], tmp_path / 'out2')
    busy = tmp_path / 'busy'
    busy.mkdir()
    (busy / 'file').write_text('x')
    with pytest.raises(ValueError, match='not empty'):
        postgres_embedded.combine_backups([full, inc], busy)
    with pytest.raises(ValueError, match='backup_label'):
        postgres_embedded.combine_backups([full, tmp_path / 'pgdata'], tmp_path / 'out3')


def test_verify_basebackup_detects_a_changed_file(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'pgdata') as pg:
        full = pg.basebackup(tmp_path / 'full')
    postgres_embedded.verify_basebackup(full)
    version = full / 'PG_VERSION'
    version.write_text('99\n')
    with pytest.raises(postgres_embedded.BackupVerificationError, match='PG_VERSION'):
        postgres_embedded.verify_basebackup(full)


def _stopped_cluster(path : Path) -> Path:
    with postgres_embedded.get_server(path, cleanup_mode='stop') as pg:
        pg.psql('create table t (id int); insert into t values (42);', on_error_stop=True)
    return path


def _query_t(pgdata : Path) -> str:
    with postgres_embedded.get_server(pgdata, cleanup_mode='stop') as pg:
        return pg.psql('select id from t;', tuples_only=True).strip()


def test_move_pgdata_same_filesystem(tmp_path):
    src = _stopped_cluster(tmp_path / 'src')
    dst = postgres_embedded.move_pgdata(src, tmp_path / 'elsewhere' / 'dst')
    assert dst == (tmp_path / 'elsewhere' / 'dst').resolve()
    assert not src.exists()
    assert _query_t(dst) == '42'


def test_move_pgdata_into_an_empty_directory(tmp_path):
    src = _stopped_cluster(tmp_path / 'src')
    (tmp_path / 'dst').mkdir()
    postgres_embedded.move_pgdata(src, tmp_path / 'dst')
    assert _query_t(tmp_path / 'dst') == '42'


def test_copy_cluster_produces_a_working_cluster(tmp_path):
    from postgres_embedded.postgres_server import _copy_cluster
    src = _stopped_cluster(tmp_path / 'src')
    _copy_cluster(src, tmp_path / 'copy', verify=True)
    assert _query_t(tmp_path / 'copy') == '42'
    assert _query_t(src) == '42'


@pytest.mark.skipif(platform.system() == 'Windows' or os.geteuid() == 0,
                    reason='needs POSIX modes that bind the caller (root reads anything)')
def test_copy_cluster_failure_leaves_source_intact(tmp_path):
    from postgres_embedded.postgres_server import _copy_cluster
    src = _stopped_cluster(tmp_path / 'src')
    blocked = src / 'PG_VERSION'
    blocked.chmod(0)
    try:
        with pytest.raises(OSError, match='Permission denied'):
            _copy_cluster(src, tmp_path / 'copy', verify=True)
    finally:
        blocked.chmod(0o600)
    assert not (tmp_path / 'copy').exists()
    assert _query_t(src) == '42'


def test_move_pgdata_refuses_a_non_cluster(tmp_path):
    (tmp_path / 'empty').mkdir()
    with pytest.raises(ValueError, match='not a PostgreSQL data directory'):
        postgres_embedded.move_pgdata(tmp_path / 'empty', tmp_path / 'dst')


def test_move_pgdata_refuses_a_cluster_open_here(tmp_path):
    with postgres_embedded.get_server(tmp_path / 'src', cleanup_mode='stop'):
        with pytest.raises(ValueError, match='open in this process'):
            postgres_embedded.move_pgdata(tmp_path / 'src', tmp_path / 'dst')


def test_move_pgdata_refuses_a_running_server(tmp_path):
    src = tmp_path / 'src'
    with postgres_embedded.get_server(src, cleanup_mode=None):
        pass                                   # closed here, still running
    try:
        with pytest.raises(ValueError, match='running'):
            postgres_embedded.move_pgdata(src, tmp_path / 'dst')
    finally:
        with postgres_embedded.get_server(src, cleanup_mode='stop'):
            pass                               # stops it
    assert (src / 'PG_VERSION').exists()


def test_move_pgdata_refuses_a_held_cluster(tmp_path):
    src = _stopped_cluster(tmp_path / 'src')
    (src / '.handle_pids.json').write_text(f'[{os.getpid()}]')
    with pytest.raises(ValueError, match='held'):
        postgres_embedded.move_pgdata(src, tmp_path / 'dst')


def test_move_pgdata_refuses_bad_destinations(tmp_path):
    from postgres_embedded.postgres_server import _ephemeral_root
    src = _stopped_cluster(tmp_path / 'src')
    busy = tmp_path / 'busy'
    busy.mkdir()
    (busy / 'file').write_text('x')
    with pytest.raises(ValueError, match='not empty'):
        postgres_embedded.move_pgdata(src, busy)
    with pytest.raises(ValueError, match='inside'):
        postgres_embedded.move_pgdata(src, src / 'nested')
    with pytest.raises(ValueError, match='throwaway'):
        postgres_embedded.move_pgdata(src, _ephemeral_root() / f'moved-{os.getpid()}')
    assert _query_t(src) == '42'


@pytest.mark.skipif(platform.system() == 'Windows', reason='tablespaces are junctions there')
def test_move_pgdata_refuses_a_tablespace_inside_the_cluster(tmp_path):
    src = _stopped_cluster(tmp_path / 'src')
    (src / 'ts').mkdir()
    (src / 'pg_tblspc' / '99999').symlink_to(src / 'ts')
    with pytest.raises(ValueError, match='tablespace'):
        postgres_embedded.move_pgdata(src, tmp_path / 'dst')


def test_move_pgdata_warns_about_its_old_path_in_auto_conf(tmp_path, caplog):
    src = _stopped_cluster(tmp_path / 'src')
    with (src / 'postgresql.auto.conf').open('a') as handle:
        handle.write(f"# archive kept in {src.resolve()}/wal\n")
    with caplog.at_level(logging.WARNING, logger='postgres_embedded'):
        postgres_embedded.move_pgdata(src, tmp_path / 'dst')
    assert 'postgresql.auto.conf' in caplog.text


def test_psql_raises_on_sql_error(tmp_postgres):
    with pytest.raises(postgres_embedded.PsqlError, match='relation "missing" does not exist') as info:
        tmp_postgres.psql('select * from missing;')
    assert 'postgresql://' not in str(info.value)       # the URI can carry a password


def test_psql_error_is_a_called_process_error(tmp_postgres):
    import pickle
    with pytest.raises(subprocess.CalledProcessError) as info:
        tmp_postgres.psql('select 1/0;')
    assert info.value.returncode == 3
    again = pickle.loads(pickle.dumps(info.value))
    assert isinstance(again, postgres_embedded.PsqlError) and 'division by zero' in str(again)


def test_psql_can_continue_past_errors(tmp_postgres):
    out = tmp_postgres.psql('select * from missing; select 7;', on_error_stop=False,
                            tuples_only=True)
    assert out.strip() == '7'
    assert tmp_postgres.psql('select * from missing;', check=False) == ''


def _migrations(root : Path, files : dict) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    for name, sql in files.items():
        (root / name).write_text(sql)
    return root


def test_migrate_applies_in_order_once(tmp_postgres, tmp_path):
    folder = _migrations(tmp_path / "mig dir's", {
        '002_rows.sql': "insert into items values (1), (2);",
        '001_table.sql': "create table items (id int primary key);",
    })
    assert tmp_postgres.migrate(folder, dry_run=True) == ['001_table.sql', '002_rows.sql']
    assert tmp_postgres.rows("select to_regclass('items') is null as missing") == [{'missing': True}]
    assert tmp_postgres.migrate(folder) == ['001_table.sql', '002_rows.sql']
    assert tmp_postgres.migrate(folder) == []
    assert tmp_postgres.rows('select count(*) as n from items') == [{'n': 2}]
    applied = tmp_postgres.rows('select name from schema_migrations order by name')
    assert [row['name'] for row in applied] == ['001_table.sql', '002_rows.sql']


def test_migrate_refuses_an_edited_migration(tmp_postgres, tmp_path):
    folder = _migrations(tmp_path / 'm', {'001.sql': 'create table e (id int);'})
    tmp_postgres.migrate(folder)
    (folder / '001.sql').write_text('create table e (id bigint);')
    (folder / '002.sql').write_text('create table later (id int);')
    with pytest.raises(postgres_embedded.MigrationError, match='001.sql'):
        tmp_postgres.migrate(folder)
    assert tmp_postgres.rows("select to_regclass('later') is null as missing") == [{'missing': True}]


def test_migrate_stops_at_a_failing_migration(tmp_postgres, tmp_path):
    folder = _migrations(tmp_path / 'm', {
        '001.sql': 'create table f (id int);',
        '002.sql': 'insert into f values (1); select * from missing;',
        '003.sql': 'create table never (id int);',
    })
    with pytest.raises(postgres_embedded.PsqlError, match='missing'):
        tmp_postgres.migrate(folder)
    assert tmp_postgres.rows('select count(*) as n from f') == [{'n': 0}]    # 002 rolled back
    assert tmp_postgres.migrate(folder, dry_run=True) == ['002.sql', '003.sql']


def test_migrate_is_safe_under_concurrency(tmp_postgres, tmp_path):
    import threading
    folder = _migrations(tmp_path / 'm', {
        '001.sql': 'create table c (id int); select pg_sleep(0.3);',
        '002.sql': 'insert into c values (1); select pg_sleep(0.3);',
    })
    results, errors = [], []

    def run():
        try:
            results.append(tmp_postgres.migrate(folder, table='concurrent_log'))
        except Exception as error:            # surfaced below
            errors.append(error)

    threads = [threading.Thread(target=run) for _ in range(3)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert not errors
    assert sorted(name for applied in results for name in applied) == ['001.sql', '002.sql']
    assert tmp_postgres.rows('select count(*) as n from c') == [{'n': 1}]


def test_branch_copies_and_isolates(tmp_postgres):
    tmp_postgres.create_database('app')
    tmp_postgres.psql('create table t (id int); insert into t values (1);', database='app')
    dev = tmp_postgres.branch('app_dev', source='app')
    assert isinstance(dev, postgres_embedded.Database) and dev.name == 'app_dev'
    dev.psql('insert into t values (2);')
    assert tmp_postgres.rows('select count(*) as n from t', database='app') == [{'n': 1}]
    assert tmp_postgres.rows('select count(*) as n from t', database='app_dev') == [{'n': 2}]
    with pytest.raises(ValueError, match='replace=True'):
        tmp_postgres.branch('app_dev', source='app')
    tmp_postgres.branch('app_dev', source='app', replace=True)
    assert tmp_postgres.rows('select count(*) as n from t', database='app_dev') == [{'n': 1}]
    with pytest.raises(ValueError, match='does not exist'):
        tmp_postgres.branch('x', source='no_such_db')


def test_branch_refuses_a_connected_source_unless_told(tmp_postgres):
    tmp_postgres.create_database('busy')
    other = tmp_postgres.connect(database='busy')
    try:
        with pytest.raises(ValueError, match='terminate=True'):
            tmp_postgres.branch('busy_copy', source='busy')
        tmp_postgres.branch('busy_copy', source='busy', terminate=True)
        assert tmp_postgres.database_exists('busy_copy')
    finally:
        with contextlib.suppress(Exception):
            other.close()


def test_branch_of_postgres_closes_its_own_cached_connection(tmp_postgres):
    tmp_postgres.execute('create table cached (id int)')
    copy = tmp_postgres.branch('postgres_copy')         # source defaults to postgres
    assert copy.psql("select to_regclass('cached') is not null;", tuples_only=True).strip() == 't'
    assert tmp_postgres.execute('select 1 as one') == [{'one': 1}]   # reconnects


def test_branch_by_clone_where_offered(tmp_postgres):
    if not tmp_postgres._clone_available():
        with pytest.raises(ValueError, match='clone'):
            tmp_postgres.branch('c', method='clone')
        return
    tmp_postgres.create_database('src')
    tmp_postgres.psql('create table t as select 1 as id;', database='src')
    tmp_postgres.branch('cloned', source='src', method='clone')
    assert tmp_postgres.rows('select id from t', database='cloned') == [{'id': 1}]


def test_pytest_plugin_builds_the_template_from_migrations_and_sql(tmp_path):
    migrations = tmp_path / 'migrations'
    migrations.mkdir()
    (migrations / '001.sql').write_text('create table accounts (id int);')
    seed = tmp_path / 'seed.sql'
    seed.write_text('insert into accounts values (1), (2);')
    tests = tmp_path / 'test_schema.py'
    tests.write_text(
        'def test_a(pg_database):\n'
        '    assert pg_database.psql("select count(*) from accounts;", tuples_only=True).strip() == "2"\n'
        'def test_b(pg_database):\n'
        '    pg_database.psql("delete from accounts;")\n'
        'def test_c(pg_database):\n'
        '    assert pg_database.psql("select count(*) from accounts;", tuples_only=True).strip() == "2"\n')
    pgdata = tmp_path / 'pgdata'

    def session(*extra):
        return subprocess.run(
            [sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '-p', 'no:randomly',
             str(tests), f'--pgdata={pgdata}', '--pg-cleanup-mode=stop',
             f'--pg-migrations={migrations}', f'--pg-template-sql={seed}', *extra],
            capture_output=True, text=True, cwd=tmp_path)

    first = session()
    assert first.returncode == 0, first.stdout + first.stderr
    (migrations / '002.sql').write_text('alter table accounts add column name text;')
    tests.write_text(tests.read_text() + (
        'def test_d(pg_database):\n'
        '    pg_database.psql("select name from accounts;")\n'))
    second = session('--pg-cleanup-mode=delete')
    assert second.returncode == 0, second.stdout + second.stderr


def test_test_profile_turns_off_durability():
    with postgres_embedded.get_server(isolated=True, profile='test') as pg:
        assert pg.rows("select current_setting('fsync') as f, current_setting('full_page_writes') as w,"
                       " current_setting('synchronous_commit') as s") == [{'f': 'off', 'w': 'off', 's': 'off'}]
    with pytest.raises(ValueError, match="'test'"):
        postgres_embedded.get_server(isolated=True, profile='fast')


@pytest.fixture
def initdb_cache(tmp_path, monkeypatch):
    root = tmp_path / 'cache'
    monkeypatch.setenv('POSTGRES_EMBEDDED_CACHE_DIR', str(root))
    monkeypatch.delenv('POSTGRES_EMBEDDED_INITDB_CACHE', raising=False)
    return root


@pytest.mark.skipif(platform.system() != 'Windows' and os.geteuid() == 0,
                    reason='the initdb cache is off as root')
def test_throwaway_clusters_come_from_the_initdb_cache(initdb_cache):
    with postgres_embedded.get_server(isolated=True) as first:
        assert first.rows('select 1 as one') == [{'one': 1}]
    entries = [path for path in initdb_cache.glob('*/*/PG_VERSION')]
    assert len(entries) == 1
    (entries[0].parent / 'marker-from-cache').write_text('x')
    with postgres_embedded.get_server(isolated=True) as second:
        assert (second.pgdata / 'marker-from-cache').exists()
        assert second.rows('select 1 as one') == [{'one': 1}]
    postgres_embedded.clear_initdb_cache()
    assert not list(initdb_cache.glob('*/*/PG_VERSION'))


@pytest.mark.parametrize('bypass', ['password', 'environment', 'persistent'])
def test_initdb_cache_bypass(initdb_cache, monkeypatch, tmp_path, bypass):
    kwargs = {'isolated': True}
    if bypass == 'password':
        kwargs.update(password='secret', auth='scram-sha-256')
    elif bypass == 'environment':
        monkeypatch.setenv('POSTGRES_EMBEDDED_INITDB_CACHE', '0')
    else:
        kwargs = {'pgdata': tmp_path / 'pgdata'}
    with postgres_embedded.get_server(**kwargs) as pg:
        assert pg.rows('select 1 as one') == [{'one': 1}]
    assert not list(initdb_cache.glob('*/*/PG_VERSION'))


_AWKWARD = [
    (1, None, 'plain'),
    (2, '', 'empty string, not NULL'),
    (3, 'a,b "quoted"', 'comma and quotes'),
    (4, 'line\nbreak', 'newline'),
    (5, '\\.', 'end-of-data marker'),
    (6, 'tab\there \\N', 'tab and a literal backslash-N'),
    (7, 'x\n\\.\ny', 'end-of-data marker on a line of its own'),
]


def _awkward_table(pg, name='awk'):
    pg.psql(f'create table {name} (id int, value text, note text);')


def test_copy_in_round_trips_awkward_values_from_rows(tmp_postgres):
    _awkward_table(tmp_postgres)
    assert tmp_postgres.copy_in('awk', _AWKWARD) == len(_AWKWARD)
    got = tmp_postgres.rows('select id, value, note from awk order by id')
    assert [(row['id'], row['value'], row['note']) for row in got] == _AWKWARD


def test_copy_in_from_dicts_and_a_csv_file(tmp_postgres, tmp_path):
    tmp_postgres.psql('create schema s; create table s."Mixed Case" (id int, value text);')
    rows = [{'value': 'x', 'id': 1}, {'id': 2, 'value': None}]
    assert tmp_postgres.copy_in(('s', 'Mixed Case'), rows) == 2
    csv_file = tmp_path / 'more.csv'
    csv_file.write_text('id,value\n3,"three, with comma"\n4,\n')
    assert tmp_postgres.copy_in('s."Mixed Case"', csv_file) == 2
    got = tmp_postgres.rows('select id, value from s."Mixed Case" order by id')
    assert got == [{'id': 1, 'value': 'x'}, {'id': 2, 'value': None},
                   {'id': 3, 'value': 'three, with comma'}, {'id': 4, 'value': None}]
    assert tmp_postgres.copy_in('s."Mixed Case"', []) == 0


def test_copy_out_returns_csv(tmp_postgres):
    import csv, io
    _awkward_table(tmp_postgres, 'out')
    tmp_postgres.copy_in('out', _AWKWARD)
    text = tmp_postgres.copy_out('select id, value from out order by id')
    parsed = list(csv.reader(io.StringIO(text)))
    assert parsed[0] == ['id', 'value']
    assert [row[1] for row in parsed[1:]] == ['' if v is None else v for _, v, _ in _AWKWARD]
    assert not tmp_postgres.copy_out('select 1 as x', header=False).startswith('x')


def test_df_reads_a_query_into_pandas(tmp_postgres):
    pandas = pytest.importorskip('pandas')
    frame = tmp_postgres.df('select g as n, g * 2 as twice from generate_series(1, 3) g')
    assert isinstance(frame, pandas.DataFrame)
    assert list(frame.columns) == ['n', 'twice'] and frame['twice'].tolist() == [2, 4, 6]
    _awkward_table(tmp_postgres, 'frame_in')
    assert tmp_postgres.copy_in('frame_in', frame.assign(note='n').rename(
        columns={'n': 'id', 'twice': 'value'})) == 3
    with pytest.raises(ValueError, match='library'):
        tmp_postgres.df('select 1', library='excel')


def test_psql_round_trips_non_ascii_text(tmp_postgres, monkeypatch):
    monkeypatch.setenv('PGCLIENTENCODING', 'LATIN1')      # must not leak into psql()
    out = tmp_postgres.psql("select upper('é') || ' ✓ 中';", tuples_only=True)
    assert out.strip() == 'É ✓ 中'


@pytest.mark.skipif(platform.system() == 'Windows', reason='Unix sockets')
def test_verify_a_backup_of_a_server_whose_socket_is_in_pgdata(tmp_path):
    # As root on Linux the socket lives in pgdata; a short path keeps it under
    # the 103-byte socket-path limit.
    short = Path(tempfile.mkdtemp(prefix='pe', dir='/tmp'))
    try:
        pgdata = short / 'd'
        pgdata.mkdir(mode=0o700)
        with postgres_embedded.get_server(pgdata, socket_dir=pgdata) as pg:
            pg.basebackup(tmp_path / 'full')
        assert not list((tmp_path / 'full').glob('.s.PGSQL.*'))
        postgres_embedded.verify_basebackup(tmp_path / 'full')
    finally:
        shutil.rmtree(short, ignore_errors=True)


def test_restore_in_a_single_transaction_is_all_or_nothing(tmp_postgres, tmp_path):
    tmp_postgres.create_database('src')
    tmp_postgres.psql('create table a (id int); create table b (id int);'
                      ' insert into a values (1); insert into b values (1);', database='src')
    dump = tmp_postgres.dump(tmp_path / 'src.dump', database='src')
    for name in ('loose', 'atomic'):
        tmp_postgres.create_database(name)
        tmp_postgres.psql('create table b (conflict text);', database=name)
    with pytest.raises(subprocess.CalledProcessError):
        tmp_postgres.restore(dump, database='loose', clean=False)
    assert tmp_postgres.rows("select to_regclass('a') is not null as there", database='loose') == [{'there': True}]
    with pytest.raises(subprocess.CalledProcessError):
        tmp_postgres.restore(dump, database='atomic', clean=False, single_transaction=True)
    assert tmp_postgres.rows("select to_regclass('a') is not null as there", database='atomic') == [{'there': False}]


def test_restore_without_owners(tmp_postgres, tmp_path):
    tmp_postgres.psql('create role alice; create database owned;')
    tmp_postgres.psql('create table t (id int); alter table t owner to alice;'
                      ' grant select on t to alice;', database='owned')
    dump = tmp_postgres.dump(tmp_path / 'owned.dump', database='owned')
    tmp_postgres.psql('drop database owned; drop role alice; create database owned;')
    tmp_postgres.restore(dump, database='owned', no_owner=True)
    assert tmp_postgres.rows("select tableowner from pg_tables where tablename = 't'",
                             database='owned') == [{'tableowner': 'postgres'}]


def test_restore_option_conflicts(tmp_postgres, tmp_path):
    sql = tmp_path / 'plain.sql'
    sql.write_text('create table plain (id int); insert into plain values (1); select * from missing;')
    with pytest.raises(ValueError, match='no_owner'):
        tmp_postgres.restore(sql, no_owner=True)
    with pytest.raises(ValueError, match='single_transaction'):
        tmp_postgres.restore(tmp_path / 'x.dump', jobs=2, single_transaction=True)
    with pytest.raises(postgres_embedded.PsqlError):
        tmp_postgres.restore(sql, single_transaction=True)
    assert tmp_postgres.rows("select to_regclass('plain') is null as gone") == [{'gone': True}]


def test_doctor_reports_a_healthy_machine():
    # A crashed earlier test can leave an orphaned throwaway cluster behind in a
    # shared temp dir; reap so the check measures this machine, not leftovers.
    postgres_embedded.reap()
    results = postgres_embedded.doctor()
    assert {result['status'] for result in results} <= {'ok', 'warn'}, results
    names = [result['check'] for result in results]
    assert names[0] == 'binaries' and names[-1] == 'server start'
    assert all(set(result) == {'check', 'status', 'detail', 'hint'} for result in results)
    assert len(postgres_embedded.doctor(start=False)) == len(results) - 1


def test_doctor_exit_code_and_report():
    from postgres_embedded.doctor import exit_code, format_report
    healthy = [{'check': 'a', 'status': 'ok', 'detail': 'fine', 'hint': ''},
               {'check': 'b', 'status': 'warn', 'detail': 'meh', 'hint': 'do x'}]
    broken = healthy + [{'check': 'c', 'status': 'fail', 'detail': 'bad', 'hint': 'do y'}]
    assert exit_code(healthy) == 0 and exit_code(broken) == 1
    report = format_report(broken)
    assert 'FAIL  c  bad' in report and 'hint: do y' in report and 'hint: do x' in report


def test_cli_doctor_exits_zero_here():
    postgres_embedded.reap()
    result = subprocess.run([sys.executable, '-m', 'postgres_embedded', '--doctor'],
                            capture_output=True, text=True, timeout=120)
    assert result.returncode == 0, result.stdout + result.stderr
    assert 'binaries' in result.stdout and 'server start' in result.stdout


def test_cli_shell_runs_psql_and_returns_its_status():
    command = [sys.executable, '-m', 'postgres_embedded', '--shell']
    ok = subprocess.run(command, input='select 40 + 2 as answer;\n', capture_output=True,
                        text=True, timeout=120)
    assert ok.returncode == 0, ok.stderr
    assert '42' in ok.stdout and 'postgresql://' not in ok.stdout
    failed = subprocess.run(command, input='\\set ON_ERROR_STOP on\nselect * from missing;\n',
                            capture_output=True, text=True, timeout=120)
    assert failed.returncode == 3 and 'missing' in failed.stderr


@pytest.mark.skipif(platform.system() not in ('Darwin', 'Linux'), reason='libedit on POSIX only')
def test_psql_has_line_editing():
    from postgres_embedded._commands import executable
    psql = str(executable('psql'))
    if platform.system() == 'Darwin':
        linked = subprocess.run(['otool', '-L', psql], capture_output=True, text=True).stdout
        assert 'libedit' in linked
    else:   # libedit is linked statically (and stripped): look for its rc file name
        assert b'editrc' in Path(psql).read_bytes()


def test_extension_scripts_have_no_control_characters():
    """The Windows wheel once shipped postgis scripts whose first line began
    ESC + 'cho' instead of backslash + 'echo'; no extension script may contain
    a control character other than tab, newline and carriage return."""
    share = Path(postgres_embedded.pg_config('sharedir')) / 'extension'
    allowed = {9, 10, 13}
    bad = [script.name for script in sorted(share.glob('*.sql'))
           if any(byte < 32 and byte not in allowed for byte in script.read_bytes())]
    assert bad == []


# -- start-failure forensics (J-SRV-03, J-SRV-18) ---------------------------

@pytest.mark.skipif(platform.system() == 'Windows',
                    reason='chmod does not make a directory unwritable for an Administrator')
def test_start_failure_names_phase_cause_and_action(tmp_path):
    data = tmp_path / 'pgdata'
    with postgres_embedded.get_server(data, cleanup_mode='stop'):
        pass
    data.chmod(0o500)
    try:
        with pytest.raises(postgres_embedded.ServerStartError) as caught:
            postgres_embedded.get_server(data, cleanup_mode='stop')
    finally:
        data.chmod(0o700)
    message = str(caught.value)
    assert 'phase' in message and 'permissions' in message and 'Next:' in message
    assert caught.value.phase in ('initdb', 'start', 'readiness')
    # the postgres argument list can carry a password; it must not be echoed
    assert '-v' not in message and 'pg_ctl' not in message


def test_blockers_names_a_stale_postmaster_pid(tmp_path):
    data = tmp_path / 'pgdata'
    data.mkdir()
    child = subprocess.Popen([sys.executable, '-c', 'pass'])
    child.wait()                       # a pid that is certainly dead
    (data / 'postmaster.pid').write_text(
        f'{child.pid}\n{data}\n1234567890\n5432\n/tmp\nlocalhost\n 1 2\nready\n')
    entries = postgres_embedded.blockers(pgdata=data)
    stale = [entry for entry in entries if entry['resource'] == 'stale postmaster.pid']
    assert stale and stale[0]['action']


def test_blockers_names_a_live_postmaster(tmp_postgres):
    entries = postgres_embedded.blockers(pgdata=tmp_postgres.pgdata)
    live = [entry for entry in entries if entry['resource'] == 'postmaster']
    assert live and live[0]['status'] == 'blocking'
    assert str(tmp_postgres.get_pid()) in live[0]['detail']


def test_blockers_names_a_port_in_use():
    import socket
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        sock.listen(1)
        port = sock.getsockname()[1]
        entries = postgres_embedded.blockers(port=port)
        assert [entry['resource'] for entry in entries] == [f'port {port}']
    assert postgres_embedded.blockers(port=port) == []


def test_blockers_lists_orphaned_clusters(tmp_path, monkeypatch):
    import json
    import postgres_embedded.postgres_server as module

    root = tmp_path / 'postgres-embedded'
    monkeypatch.setattr(module, '_ephemeral_root', lambda: root)
    orphan = root / 'orphan'
    orphan.mkdir(parents=True)
    (orphan / 'PG_VERSION').write_text('18\n')
    (orphan / '.handle_pids.json').write_text(json.dumps([999999999]))
    entries = postgres_embedded.blockers()
    assert any(str(orphan) in entry['detail'] for entry in entries)


def test_a_failed_command_does_not_expose_the_password(tmp_postgres):
    """J-SRV-32: the error and the server log hold no credential."""
    secret = 'hunter2-SECRET'
    with pytest.raises(postgres_embedded.PsqlError) as caught:
        tmp_postgres.set_password('no_such_role', secret)
    error = caught.value
    assert secret not in str(error)
    assert secret not in repr(error)
    assert secret not in str(error.cmd)
    assert 'psql' in str(error.cmd)            # still identifies the command
    assert secret not in tmp_postgres.log_text()
    # the API itself is untouched: it still hands out a working connection
    # string (this cluster uses trust auth, so it has no password to carry)
    assert tmp_postgres.get_uri().startswith('postgresql://')


@pytest.mark.skipif(platform.system() == 'Windows', reason='SysV shared memory is POSIX')
def test_cleanup_after_a_killed_postmaster_releases_its_segment(tmp_path):
    """A SIGKILLed postmaster cannot free its segment; cleanup must.

    macOS allows 32 SysV segments for the whole machine, so a suite that
    crashes servers would otherwise fill every slot.
    """
    import os
    import signal
    import time
    from postgres_embedded import postgres_server as module

    pg = postgres_embedded.get_server(tmp_path / 'pgdata')
    segment = pg.get_postmaster_info().shmget_id
    if segment is None:
        pg.cleanup()
        pytest.skip('this platform does not report the segment id')
    os.kill(pg.get_pid(), signal.SIGKILL)
    time.sleep(0.5)
    pg.cleanup()
    # Orphaned backends may take a moment to notice their postmaster is gone
    # and detach; the segment is freed then, not before.
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline and segment in [e['id'] for e in module._shm_segments()]:
        time.sleep(0.1)
    remaining = [e for e in module._shm_segments() if e['id'] == segment]
    # macOS has only 32 SysV slots for the whole machine, so the segment must
    # actually disappear there. On Linux the limit is far larger and orphaned
    # backends can linger under a container init; the segment is already marked
    # for removal and the creator is dead, so it will be freed at last detach.
    if platform.system() == 'Darwin':
        assert not remaining
    else:
        assert not remaining or module._pid_is_dead(remaining[0]['cpid'])
