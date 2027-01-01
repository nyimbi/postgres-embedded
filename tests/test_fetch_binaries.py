"""pip install git+https://... fetches the release wheel's binaries (fetch_binaries.py)."""

import base64
import hashlib
import importlib.util
import os
import shutil
import stat
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location('fetch_binaries', ROOT / 'fetch_binaries.py')
fb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fb)

RELEASE_ASSETS = [   # the assets of the v18.6.4 release
    ('Darwin', 'arm64', 'macosx_11_0_arm64'),
    ('Darwin', 'x86_64', 'macosx_11_0_x86_64'),
    ('Linux', 'aarch64', 'manylinux_2_28_aarch64'),
    ('Linux', 'x86_64', 'manylinux_2_28_x86_64'),
    ('Linux', 'armv7l', 'manylinux_2_31_armv7l'),
    ('Windows', 'AMD64', 'win_amd64'),
]


def make_wheel(path, version='18.6.4', files=None, corrupt=None, extra=None):
    """A wheel with a tiny pginstall tree and a correct RECORD."""
    files = files or {'postgres_embedded/pginstall/bin/postgres': b'#!/bin/sh\necho pg\n',
                      'postgres_embedded/pginstall/share/x.sql': b'select 1;\n',
                      'postgres_embedded/__init__.py': b'# python layer\n'}
    dist = f'postgres_embedded-{version}.dist-info'
    members = dict(files, **{f'{dist}/METADATA': f'Name: postgres-embedded\nVersion: {version}\n'.encode()})
    record = []
    for name, data in members.items():
        digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b'=').decode()
        record.append(f'{name},sha256={digest},{len(data)}')
    record.append(f'{dist}/RECORD,,')
    with zipfile.ZipFile(path, 'w') as archive:
        for name, data in members.items():
            info = zipfile.ZipInfo(name)
            info.external_attr = ((0o755 if name.endswith('/postgres') else 0o644) | stat.S_IFREG) << 16
            archive.writestr(info, corrupt.get(name, data) if corrupt else data)
        for name, data in (extra or {}).items():
            archive.writestr(name, data)
        archive.writestr(f'{dist}/RECORD', '\n'.join(record) + '\n')
    return Path(path)


@pytest.mark.parametrize('system, machine, tag', RELEASE_ASSETS)
def test_platform_table_names_every_release_asset(system, machine, tag):
    assert fb.wheel_name('18.6.4', system, machine) == f'postgres_embedded-18.6.4-py3-none-{tag}.whl'


def test_unknown_platform_is_refused():
    with pytest.raises(fb.FetchError, match='no prebuilt binaries.*POSTGRES_EMBEDDED_NO_FETCH'):
        fb.wheel_name('18.6.4', 'FreeBSD', 'amd64')


def test_unpack_keeps_pginstall_only_and_the_executable_bit(tmp_path):
    wheel = make_wheel(tmp_path / 'w.whl')
    target = tmp_path / 'build'
    fb.unpack(wheel, target, '18.6.4')
    assert (target / 'postgres_embedded/pginstall/share/x.sql').read_text() == 'select 1;\n'
    assert not (target / 'postgres_embedded/__init__.py').exists()
    if os.name != 'nt':
        assert os.access(target / 'postgres_embedded/pginstall/bin/postgres', os.X_OK)


def test_unpack_rejects_a_changed_member(tmp_path):
    wheel = make_wheel(tmp_path / 'w.whl', corrupt={'postgres_embedded/pginstall/bin/postgres': b'tampered'})
    with pytest.raises(fb.FetchError, match='hash'):
        fb.unpack(wheel, tmp_path / 'build', '18.6.4')
    assert not (tmp_path / 'build' / 'postgres_embedded' / 'pginstall').exists()


def test_unpack_rejects_paths_that_escape(tmp_path):
    wheel = make_wheel(tmp_path / 'w.whl', extra={'postgres_embedded/pginstall/../../evil.txt': b'x'})
    with pytest.raises(fb.FetchError, match='escape'):
        fb.unpack(wheel, tmp_path / 'build', '18.6.4')
    assert not (tmp_path / 'evil.txt').exists()


def test_unpack_rejects_another_postgres_version(tmp_path):
    wheel = make_wheel(tmp_path / 'w.whl', version='19.1.0')
    with pytest.raises(fb.FetchError, match='PostgreSQL 19.1'):
        fb.unpack(wheel, tmp_path / 'build', '18.6.5')
    fb.unpack(make_wheel(tmp_path / 'ok.whl', version='18.6.4'), tmp_path / 'build2', '18.6.5')


def test_remote_sources_must_be_https(tmp_path):
    with pytest.raises(fb.FetchError, match='https'):
        fb.download('http://example.com/w.whl', tmp_path / 'w.whl')


def test_source_prefers_the_environment_then_the_release_url():
    assert fb.wheel_source('18.6.4', 'Linux', 'x86_64', {'POSTGRES_EMBEDDED_BINARIES_URL': '/x/w.whl'}) == '/x/w.whl'
    url = fb.wheel_source('18.6.4', 'Linux', 'x86_64', {})
    assert url == ('https://github.com/nyimbi/postgres-embedded/releases/download/v18.6.4/'
                   'postgres_embedded-18.6.4-py3-none-manylinux_2_28_x86_64.whl')


def test_ensure_skips_a_tree_that_has_binaries_and_honours_no_fetch(tmp_path):
    root = tmp_path / 'tree'
    (root / 'src/postgres_embedded/pginstall/bin').mkdir(parents=True)
    env = {'POSTGRES_EMBEDDED_BINARIES_URL': '/nonexistent.whl'}
    assert fb.ensure(root, tmp_path / 'b', '18.6.4', editable=False, env=env) == 'present'
    bare = tmp_path / 'bare'
    (bare / 'src/postgres_embedded').mkdir(parents=True)
    assert fb.ensure(bare, tmp_path / 'b', '18.6.4', editable=False,
                     env={'POSTGRES_EMBEDDED_NO_FETCH': '1'}) == 'skipped'


def test_a_wheel_built_from_a_tree_without_binaries_contains_them(tmp_path):
    tree = tmp_path / 'tree'
    for name in ('setup.py', 'pyproject.toml', 'wheel_tag.py', 'fetch_binaries.py', 'MANIFEST.in',
                 'README.md', 'LICENSE', 'NOTICE', 'THIRD_PARTY_NOTICES.md'):
        shutil.copy(ROOT / name, tree / name) if tree.exists() else (tree.mkdir(), shutil.copy(ROOT / name, tree / name))
    shutil.copytree(ROOT / 'src', tree / 'src', ignore=shutil.ignore_patterns('pginstall', '__pycache__', '*.egg-info'))
    wheel = make_wheel(tmp_path / 'release.whl', version='19.0.0')
    env = {**os.environ, 'POSTGRES_EMBEDDED_BINARIES_URL': str(wheel)}
    out = tmp_path / 'out'
    # Build the way a user would. Running setup.py directly needs setuptools
    # in this venv, which a bare `uv venv` (and some CI venvs) does not have;
    # an isolated build gets it from PyPI instead.
    import importlib.util
    if importlib.util.find_spec('pip') is not None:
        command = [sys.executable, '-m', 'pip', 'wheel', '.', '--no-deps', '-w', str(out)]
    elif importlib.util.find_spec('build') is not None:
        command = [sys.executable, '-m', 'build', '--wheel', '--outdir', str(out)]
    else:
        pytest.skip('neither pip nor build is installed in this environment')
    result = subprocess.run(command, cwd=tree, env=env, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    built = next(out.glob('*.whl'))
    with zipfile.ZipFile(built) as archive:
        names = archive.namelist()
        assert 'postgres_embedded/pginstall/bin/postgres' in names
        info = archive.getinfo('postgres_embedded/pginstall/bin/postgres')
        assert (info.external_attr >> 16) & 0o111 or os.name == 'nt'
        assert 'postgres_embedded/postgres_server.py' in names


def test_version_from_tags_picks_the_newest_on_that_major():
    tags = ['v19.0.0', 'v18.6.5', 'v19.0.1', 'v17.9', 'v18.7.0-rc1']
    assert fb._version_from_tags(tags, '19') == '19.0.1'
    # pre-release tags are skipped: only numeric versions are installable
    assert fb._version_from_tags(tags, '18') == '18.6.5'
    assert fb._version_from_tags(tags, '16') is None


def test_binary_version_honours_an_exact_override():
    assert fb.binary_version('19.0.0', {'POSTGRES_EMBEDDED_PG_MAJOR': '18.6.3'}) == '18.6.3'
    assert fb.binary_version('19.0.0', {}) == '19.0.0'
