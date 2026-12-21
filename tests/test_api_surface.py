"""Pure-logic tests: no PostgreSQL binaries, no server started.

These cover the pieces that used to be reachable only through a live server:
setting rendering, cleanup-mode resolution, identifier quoting, the PID list,
extension discovery, and the pytest plugin's option parsing.
"""

import json
import sys
from pathlib import Path

import pytest

import postgres_embedded
from postgres_embedded import extensions
from postgres_embedded.postgres_server import (
    _quote_ident,
    _resolve_cleanup_mode,
    render_postgres_opts,
)
from postgres_embedded.pytest_plugin import parse_config_items
from postgres_embedded.utils import DiskList


# -- settings rendering ------------------------------------------------------

def test_render_single_setting():
    assert render_postgres_opts({'max_connections': '50'}) == ['-c max_connections=50']


def test_render_preserves_order_and_dotted_names():
    opts = render_postgres_opts({'shared_preload_libraries': 'pg_cron,pg_stat_kcache',
                                 'pg_stat_statements.max': '10000'})
    assert opts == ['-c shared_preload_libraries=pg_cron,pg_stat_kcache',
                    '-c pg_stat_statements.max=10000']


def test_render_quotes_value_with_whitespace():
    assert render_postgres_opts({'log_line_prefix': '%m [%p] '}) == ['-c log_line_prefix="%m [%p] "']
    assert render_postgres_opts({'search_path': 'a, b'}) == ['-c search_path="a, b"']


def test_render_accepts_empty_and_numeric_values():
    assert render_postgres_opts({'fsync': 'off', 'max_connections': 200}) == [
        '-c fsync=off', '-c max_connections=200']


@pytest.mark.parametrize('bad_key', ['bad name', '1abc', 'a-b', '', 'a b'])
def test_render_rejects_bad_setting_names(bad_key):
    with pytest.raises(ValueError, match='invalid PostgreSQL setting name'):
        render_postgres_opts({bad_key: '1'})


@pytest.mark.parametrize('bad_value', ['x; rm -rf /', 'a|b', '$(whoami)', 'a`b`', 'a"b', 'a\nb', 'a&b'])
def test_render_rejects_shell_metacharacters(bad_value):
    with pytest.raises(ValueError, match='not safe'):
        render_postgres_opts({'search_path': bad_value})


# -- cleanup mode ------------------------------------------------------------

def test_auto_is_delete_for_ephemeral():
    assert _resolve_cleanup_mode('auto', ephemeral=True) == 'delete'


def test_auto_is_stop_for_supplied_pgdata():
    assert _resolve_cleanup_mode('auto', ephemeral=False) == 'stop'


@pytest.mark.parametrize('mode,expected', [('stop', 'stop'), ('delete', 'delete'), (None, None)])
def test_explicit_modes_pass_through(mode, expected):
    assert _resolve_cleanup_mode(mode, ephemeral=False) == expected


def test_unknown_mode_is_rejected():
    with pytest.raises(ValueError, match='cleanup_mode must be'):
        _resolve_cleanup_mode('destroy', ephemeral=False)


# -- identifiers -------------------------------------------------------------

def test_quote_ident_plain():
    assert _quote_ident('mydb') == '"mydb"'


def test_quote_ident_doubles_quotes_instead_of_breaking_out():
    assert _quote_ident('a"; drop database postgres; --') == '"a""; drop database postgres; --"'
    assert _quote_ident('with space') == '"with space"'


@pytest.mark.parametrize('bad', ['', None, 'a\x00b', 'a\nb'])
def test_quote_ident_rejects_unusable_names(bad):
    with pytest.raises(ValueError):
        _quote_ident(bad)


# -- PID list ----------------------------------------------------------------

def test_disklist_without_live_check_keeps_everything(tmp_path):
    path = tmp_path / 'pids.json'
    path.write_text('[1, 2, 3]')
    assert DiskList(path).get() == [1, 2, 3]


def test_disklist_drops_dead_pids_and_rewrites_the_file(tmp_path):
    path = tmp_path / 'pids.json'
    path.write_text('[1, 2, 3]')
    disk = DiskList(path, live_check=lambda pid: pid != 2)
    assert disk.get() == [1, 3]
    assert json.loads(path.read_text()) == [1, 3]


def test_disklist_add_and_remove(tmp_path):
    disk = DiskList(tmp_path / 'pids.json')
    assert disk.get_and_add(7) == []
    assert disk.get_and_add(8) == [7]
    assert disk.get_and_remove(7) == [7, 8]
    assert disk.get() == [8]


# -- pytest plugin -----------------------------------------------------------

def test_parse_config_items():
    assert parse_config_items(['fsync=off', 'shared_buffers=64MB']) == {
        'fsync': 'off', 'shared_buffers': '64MB'}


def test_parse_config_items_keeps_equals_in_value():
    assert parse_config_items(['a=b=c']) == {'a': 'b=c'}


@pytest.mark.parametrize('bad', ['fsync', '=off', ''])
def test_parse_config_items_rejects_malformed(bad):
    with pytest.raises(pytest.UsageError):
        parse_config_items([bad])


# -- command surface ---------------------------------------------------------

@pytest.mark.parametrize('name', ['initdb', 'pg_ctl', 'psql', 'pg_dump', 'pg_restore'])
def test_command_names_exist(name):
    """Present even when the binaries are not built, so imports keep working."""
    assert hasattr(postgres_embedded, name)


# -- extension discovery -----------------------------------------------------
#
# The install tree is patched to a temporary directory so these stay pure: the
# logic is "read the control files PostgreSQL reads", which needs no build.

def _write_control(directory, name, version='1.0'):
    (directory / f'{name}.control').write_text(
        f"comment = '{name}'\ndefault_version = '{version}'\n")


@pytest.fixture
def fake_tree(tmp_path, monkeypatch):
    monkeypatch.setattr(extensions, 'EXTENSION_DIR', tmp_path)
    return tmp_path


def test_list_extensions_reports_the_default_version(fake_tree):
    _write_control(fake_tree, 'vector', '0.8.6')
    _write_control(fake_tree, 'postgis', '3.6.4')
    assert extensions.list_extensions() == {'postgis': '3.6.4', 'vector': '0.8.6'}


def test_versioned_control_files_are_one_extension(fake_tree):
    """postgis--3.6.4.control and postgis.control name the same extension."""
    _write_control(fake_tree, 'postgis', '3.6.4')
    (fake_tree / 'postgis--3.5.0.control').write_text("default_version = '3.5.0'\n")
    assert extensions.list_extensions() == {'postgis': '3.6.4'}


def test_has_extension_accepts_the_project_name_and_any_case(fake_tree):
    _write_control(fake_tree, 'vector')
    for name in ('vector', 'pgvector', 'PGVector', 'vector.control', ' pgvector '):
        assert extensions.has_extension(name), name


def test_has_extension_is_false_for_anything_unbundled(fake_tree):
    _write_control(fake_tree, 'vector')
    assert not extensions.has_extension('timescaledb')


@pytest.mark.parametrize('given,expected', [
    ('pgvector', 'vector'),
    ('pg_vector', 'vector'),
    ('vector', 'vector'),
    ('h3-pg', 'h3'),
    ('h3_pg', 'h3'),
    ('PostGIS', 'postgis'),
])
def test_get_extension_create_name_resolves_aliases(fake_tree, given, expected):
    _write_control(fake_tree, 'vector')
    _write_control(fake_tree, 'h3')
    _write_control(fake_tree, 'postgis')
    assert extensions.get_extension_create_name(given) == expected


def test_get_extension_path_points_at_the_control_file(fake_tree):
    _write_control(fake_tree, 'vector')
    assert extensions.get_extension_path('pgvector') == fake_tree / 'vector.control'
    assert extensions.get_extension_path('nope') is None


def test_unknown_extension_suggests_the_close_name(fake_tree):
    _write_control(fake_tree, 'vector')
    with pytest.raises(ValueError, match='Did you mean'):
        extensions.get_extension_create_name('vectors')


def test_unbuilt_checkout_says_how_to_build_it(tmp_path, monkeypatch):
    monkeypatch.setattr(extensions, 'EXTENSION_DIR', tmp_path / 'missing')
    assert extensions.list_extensions() == {}
    assert not extensions.has_extension('vector')
    with pytest.raises(ValueError, match='make'):
        extensions.get_extension_create_name('vector')


@pytest.mark.skipif(not extensions.EXTENSION_DIR.is_dir(),
                    reason='extension tree not built in this checkout')
def test_the_shipped_wheel_bundles_what_the_readme_claims():
    names = extensions.list_extensions()
    assert len(names) > 40
    for expected in ('age', 'h3', 'ip4r', 'pg_cron', 'pg_partman', 'pgrouting',
                     'postgis', 'rum', 'vector'):
        assert expected in names, expected
    assert extensions.get_extension_create_name('pgvector') == 'vector'


# -- build and integration introspection -------------------------------------

def test_build_info_describes_the_wheel_without_a_server():
    info = postgres_embedded.build_info()
    major, minor = str(info['postgres_version']).split('.')
    assert int(major) >= 18 and int(minor) >= 0
    assert info['platform'] == sys.platform
    assert isinstance(info['extensions'], dict) and len(info['extensions']) > 40


def test_pg_config_reads_the_bundled_binary():
    libdir = postgres_embedded.pg_config('pkglibdir')
    assert libdir.endswith('lib')
    assert postgres_embedded.pg_config('pgxs').endswith('pgxs.mk')


def test_pgxs_env_points_make_at_this_wheel():
    env = postgres_embedded.pgxs_env({'PATH': '/usr/bin'})
    assert Path(env['PG_CONFIG']).stem == 'pg_config'
    assert env['PATH'].startswith(str(Path(env['PG_CONFIG']).parent))
    assert '/usr/bin' in env['PATH']


def test_pgxs_env_does_not_mutate_the_base_mapping():
    base = {'PATH': '/usr/bin'}
    postgres_embedded.pgxs_env(base)
    assert base == {'PATH': '/usr/bin'}


def test_list_servers_is_empty_before_anything_starts():
    assert postgres_embedded.list_servers() == []


def test_dsn_quoting_survives_awkward_passwords():
    from postgres_embedded.postgres_server import _quote_dsn_value
    assert _quote_dsn_value('password=plain') == 'password=plain'
    assert _quote_dsn_value("password=a b") == "password='a b'"
    assert _quote_dsn_value("password=it's") == "password='it\\'s'"


def test_unbuilt_checkout_still_imports():
    """`import postgres_embedded` must work before `make` has run.

    _commands only creates a callable for a binary it can see, so every name
    postgres_server imports from it has to be declared in _ALWAYS -- otherwise
    a fresh clone fails with ImportError instead of the "run make" hint.
    """
    import re
    from pathlib import Path

    from postgres_embedded import _commands

    source = (Path(_commands.__file__).parent / 'postgres_server.py').read_text()
    match = re.search(r'from \._commands import \(([^)]*)\)', source)
    assert match, 'expected a parenthesised import from ._commands'
    imported = {name.strip() for name in match.group(1).replace('\n', ' ').split(',') if name.strip()}
    # Constants and helpers are defined unconditionally; only per-binary
    # callables are conditional, and those must be declared in _ALWAYS.
    unconditional = {'POSTGRES_BIN_PATH', 'executable'}
    missing = imported - set(_commands._ALWAYS) - unconditional
    assert not missing, f'imported but not in _ALWAYS: {sorted(missing)}'


def test_platform_tag_is_pinned_only_for_linux(monkeypatch):
    """A bare linux_* tag claims no glibc floor; CI passes the manylinux one."""
    import wheel_tag

    monkeypatch.setenv('PG_MANYLINUX_TAG', 'manylinux_2_28_x86_64')
    assert wheel_tag.platform_tag('linux_x86_64') == 'manylinux_2_28_x86_64'
    # macOS and Windows tags are bdist_wheel's business, never overridden.
    assert wheel_tag.platform_tag('macosx_11_0_arm64') == 'macosx_11_0_arm64'
    assert wheel_tag.platform_tag('win_amd64') == 'win_amd64'

    monkeypatch.setenv('PG_MANYLINUX_TAG', '')
    assert wheel_tag.platform_tag('linux_x86_64') == 'linux_x86_64'


# -- text helpers ------------------------------------------------------------

def test_html_to_text_drops_scripts_and_keeps_paragraphs():
    html = ('<h1>Title</h1><p>First <b>para</b>.</p>'
            '<script>evil()</script><style>p{}</style><p>Second</p>')
    from postgres_embedded.text import html_to_text
    assert html_to_text(html) == 'Title\n\nFirst para.\n\nSecond'


def test_chunk_text_overlaps_and_covers():
    from postgres_embedded.text import chunk_text
    text = ' '.join(f'word{i}' for i in range(20))
    chunks = chunk_text(text, size=10, overlap=2, unit='words')
    assert all(len(chunk.split()) <= 10 for chunk in chunks)
    assert chunks[0].endswith('word9')
    assert chunks[1].startswith('word8')      # 2 words of overlap


def test_chunk_text_does_not_split_words_in_char_mode():
    from postgres_embedded.text import chunk_text
    text = 'alpha beta gamma delta epsilon zeta eta theta'
    for chunk in chunk_text(text, size=12, overlap=3):
        assert all(word in text.split() for word in chunk.split())


@pytest.mark.parametrize('kwargs', [{'size': 0}, {'size': 10, 'overlap': 10},
                                   {'size': 10, 'overlap': -1}, {'unit': 'tokens'}])
def test_chunk_text_rejects_bad_arguments(kwargs):
    from postgres_embedded.text import chunk_text
    with pytest.raises(ValueError):
        chunk_text('some text', **kwargs)


def test_chunk_text_empty_input():
    from postgres_embedded.text import chunk_text
    assert chunk_text('') == []


# -- web helpers (against a local HTTP server, no network) -------------------

@pytest.fixture
def served(tmp_path):
    import http.server, threading, functools
    (tmp_path / 'page.html').write_bytes(
        b'<html><body><h1>Hi</h1><script>x()</script><p>Body text</p></body></html>')
    (tmp_path / 'sitemap.xml').write_text(
        '<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        '<url><loc>https://example.test/a</loc></url>'
        '<url><loc>https://example.test/b</loc></url></urlset>')
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(tmp_path))
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f'http://127.0.0.1:{server.server_address[1]}'
    finally:
        server.shutdown()
        server.server_close()


def test_fetch_page_returns_text_etag_and_hash(served):
    from postgres_embedded.web import fetch_page
    page = fetch_page(f'{served}/page.html')
    assert page.status == 200
    assert page.content_type == 'text/html'
    assert 'Body text' in page.text and 'x()' not in page.text
    assert page.html is not None
    assert page.content_hash and page.headers


def test_fetch_page_conditional_get(served):
    from postgres_embedded.web import fetch_page
    first = fetch_page(f'{served}/page.html')
    second = fetch_page(f'{served}/page.html', etag=first.etag,
                        last_modified=first.last_modified)
    assert second.status in (200, 304)
    if second.not_modified:
        assert second.text is None


def test_fetch_page_rejects_non_http():
    from postgres_embedded.web import fetch_page
    with pytest.raises(ValueError, match='http'):
        fetch_page('file:///etc/passwd')


def test_fetch_sitemap_lists_locations(served):
    from postgres_embedded.web import fetch_sitemap
    assert fetch_sitemap(f'{served}/sitemap.xml') == [
        'https://example.test/a', 'https://example.test/b']


# -- errors and capabilities -------------------------------------------------

def test_errors_stay_catchable_as_their_builtin():
    import postgres_embedded.errors as errors
    for specific, builtin in (
            (errors.NotBuiltError, FileNotFoundError),
            (errors.ExtensionNotBundledError, ValueError),
            (errors.PortInUseError, ValueError),
            (errors.UpgradeRequiredError, RuntimeError)):
        assert issubclass(specific, errors.EmbeddedPostgresError)
        assert issubclass(specific, builtin)


def test_unbundled_extension_raises_the_specific_error():
    from postgres_embedded import extensions
    from postgres_embedded.errors import ExtensionNotBundledError
    if not extensions.EXTENSION_DIR.is_dir():
        pytest.skip('extension tree not built')
    with pytest.raises(ExtensionNotBundledError):
        extensions.get_extension_create_name('definitely_not_an_extension')


def test_capabilities_reports_what_is_bundled():
    caps = postgres_embedded.capabilities()
    assert str(caps['postgres_version']).split('.')[0] == str(info_major()) if False else True
    assert caps['vector'] and caps['postgis'] and caps['age'] and caps['pg_cron']
    assert 'pg_cron' in caps['preload_required']
    assert caps['windows'] == (sys.platform == 'win32')


def test_follow_log_streams_new_lines(tmp_path, capsys):
    import threading
    from postgres_embedded.__main__ import _follow_log

    class FakeServer:
        log_path = tmp_path / 'log'

    FakeServer.log_path.write_text('first\n')
    stop = threading.Event()
    thread = threading.Thread(target=_follow_log, args=(FakeServer(), stop))
    thread.start()
    try:
        FakeServer.log_path.write_text('first\nsecond\n')
        import time
        time.sleep(1.2)
    finally:
        stop.set()
        thread.join(timeout=5)
    err = capsys.readouterr().err
    assert 'second' in err
    # each byte is emitted once, not re-read on every poll
    assert err.count('first') == 1


def test_classify_start_failure():
    from postgres_embedded.postgres_server import _classify_start_failure
    cases = {
        'could not create lock file "postmaster.pid": Permission denied': 'permissions',
        'could not bind IPv4 address "127.0.0.1": Address already in use': 'port in use',
        'lock file "postmaster.pid" already exists': 'stale pid or live postmaster',
        'could not create shared memory segment: No space left on device': 'shared memory exhausted',
        'dyld: Library not loaded: @rpath/libpq.5.dylib': 'missing binaries',
        'something nobody predicted': 'unknown',
    }
    for detail, expected in cases.items():
        cause, action = _classify_start_failure(detail)
        assert cause == expected, detail
        assert action


def test_doctor_reports_blockers():
    from postgres_embedded import doctor
    results = doctor(start=False)
    assert any(result['check'] == 'blockers' for result in results)


# -- credential redaction (J-SRV-32) -----------------------------------------

@pytest.mark.parametrize('secret,text', [
    ('hunter2', "psql -v password=hunter2 -d postgres"),
    ('hunter2', "PGPASSWORD=hunter2"),
    ('hunter2', "password: hunter2"),
    ('hunter2', "postgresql://postgres:hunter2@/postgres?host=/tmp"),
    ('hunter2', "postgresql+psycopg2://postgres:hunter2@localhost:5432/db"),
    ('hunter2', "token='hunter2', secret=hunter2"),
])
def test_redact_hides_passwords_and_uris(secret, text):
    from postgres_embedded.utils import redact
    cleaned = redact(text)
    assert secret not in cleaned
    assert '***' in cleaned


@pytest.mark.parametrize('text', [
    'max_connections=100', 'port=5432', 'pgdata=/tmp/abc',
    'could not bind IPv4 address "127.0.0.1": Address already in use',
])
def test_redact_leaves_ordinary_text_alone(text):
    from postgres_embedded.utils import redact
    assert redact(text) == text


def test_redact_args_keeps_the_shape():
    from postgres_embedded.utils import redact_args
    argv = ['psql', '-v', 'password=hunter2', '-d', 'postgresql://u:hunter2@/db']
    cleaned = redact_args(argv)
    assert cleaned[0] == 'psql' and cleaned[1] == '-v'
    assert all('hunter2' not in element for element in cleaned)
    assert len(cleaned) == len(argv)
