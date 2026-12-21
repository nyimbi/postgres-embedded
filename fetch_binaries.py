"""Fetch the PostgreSQL binaries when a wheel is built from a git checkout.

The binaries (``postgres_embedded/pginstall``) are a build artifact: ``make``
produces them and CI ships them in the release wheels. A tree without them,
which is what ``pip install git+https://...`` builds, would give a package that
cannot start a server. ``ensure`` downloads the release wheel for this machine,
checks it against its own RECORD and unpacks ``pginstall`` into the build.

Loaded by path from setup.py (an isolated build does not put the project root
on sys.path), so this file imports only the standard library.
"""

import base64
import csv
import hashlib
import io
import json
import os
import platform
import shutil
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from typing import Mapping, Optional

REPO = 'nyimbi/postgres-embedded'
PREFIX = 'postgres_embedded/pginstall/'

#: (system, machine) -> platform tag of the release wheel for it.
_TAGS = {
    ('Darwin', 'arm64'): 'macosx_11_0_arm64',
    ('Darwin', 'x86_64'): 'macosx_11_0_x86_64',
    ('Linux', 'x86_64'): 'manylinux_2_28_x86_64',
    ('Linux', 'aarch64'): 'manylinux_2_28_aarch64',
    ('Linux', 'armv7l'): 'manylinux_2_31_armv7l',
    ('Linux', 'armv8l'): 'manylinux_2_31_armv7l',      # 32-bit userland on a 64-bit kernel
    ('Windows', 'AMD64'): 'win_amd64',
}

_HINT = ('Set POSTGRES_EMBEDDED_BINARIES_URL to a release wheel (an https:// URL or a '
         'path), or POSTGRES_EMBEDDED_PG_MAJOR=18|19 to pick that PostgreSQL line, or '
         'POSTGRES_EMBEDDED_NO_FETCH=1 to build the Python layer alone and run `make` '
         'in pgbuild/ for the binaries.')


class FetchError(RuntimeError):
    pass


def wheel_name(version : str, system : str, machine : str) -> str:
    tag = _TAGS.get((system, machine))
    if tag is None:
        raise FetchError(f'no prebuilt binaries for {system} {machine}. {_HINT}')
    return f'postgres_embedded-{version}-py3-none-{tag}.whl'


def wheel_source(version : str, system : str, machine : str, env : Mapping[str, str]) -> str:
    """Where to get the wheel: the environment's choice, else the release URL."""
    override = env.get('POSTGRES_EMBEDDED_BINARIES_URL')
    if override:
        return override
    name = wheel_name(version, system, machine)
    return f'https://github.com/{REPO}/releases/download/v{version}/{name}'


def _version_from_tags(tags, major : str):
    """Highest version among release tags on the given PostgreSQL major."""
    wanted = []
    for tag in tags:
        tag = tag.lstrip('v')
        parts = tag.split('.')
        if len(parts) >= 2 and parts[0] == str(major):
            try:
                wanted.append((tuple(int(part) for part in parts), tag))
            except ValueError:
                continue
    return max(wanted)[1] if wanted else None


def _release_version_for_major(major : str) -> str:
    """Resolve a PostgreSQL major to the newest release tag that carries it."""
    request = urllib.request.Request(
        f'https://api.github.com/repos/{REPO}/releases?per_page=100',
        headers={'Accept': 'application/vnd.github+json'})
    with urllib.request.urlopen(request, timeout=60) as response:
        tags = [entry['tag_name'] for entry in json.load(response)]
    version = _version_from_tags(tags, major)
    if version is None:
        raise FetchError(f'no release carries PostgreSQL {major}. {_HINT}')
    return version


def binary_version(tree_version : str, env : Mapping[str, str]) -> str:
    """The release whose binaries to use for this tree.

    ``POSTGRES_EMBEDDED_PG_MAJOR`` may be a full version (``18.6.3``, used as
    is) or a major (``18``, resolved against the release list). Without it the
    tree's own version is used.
    """
    wanted = (env.get('POSTGRES_EMBEDDED_PG_MAJOR') or '').strip()
    if not wanted:
        return tree_version
    if '.' in wanted:
        return wanted
    return _release_version_for_major(wanted)


def _major_minor(version : str) -> str:
    return '.'.join(version.split('.')[:2])


def _latest_release_version() -> str:
    """Version of the newest GitHub release, read from the redirect of /releases/latest."""
    request = urllib.request.Request(f'https://github.com/{REPO}/releases/latest', method='HEAD')
    with urllib.request.urlopen(request, timeout=60) as response:
        final = response.geturl()
    tag = final.rstrip('/').rsplit('/', 1)[-1]
    if not tag.startswith('v'):
        raise FetchError(f'could not read the latest release from {final}')
    return tag[1:]


def download(source : str, dest : Path) -> None:
    """Copy a local wheel, or download an https one, to ``dest``."""
    if source.startswith('file://'):
        source = urllib.request.url2pathname(source[len('file://'):])
    if '://' not in source:
        shutil.copyfile(source, dest)
        return
    if not source.startswith('https://'):
        raise FetchError(f'refusing to download binaries over a non-https URL: {source}')
    print(f'postgres-embedded: downloading {source}', file=sys.stderr)
    last = None
    for _ in range(3):
        try:
            with urllib.request.urlopen(source, timeout=60) as response, open(dest, 'wb') as out:
                shutil.copyfileobj(response, out)
            return
        except urllib.error.HTTPError as error:
            if error.code == 404:
                raise
            last = error
        except (urllib.error.URLError, OSError) as error:
            last = error
    raise FetchError(f'could not download {source}: {last}. {_HINT}')


def _record_hashes(archive : zipfile.ZipFile) -> Mapping[str, str]:
    names = [n for n in archive.namelist() if n.endswith('.dist-info/RECORD')]
    if len(names) != 1:
        raise FetchError('the wheel has no RECORD to verify against')
    hashes = {}
    for row in csv.reader(io.StringIO(archive.read(names[0]).decode())):
        if len(row) >= 2 and row[1].startswith('sha256='):
            hashes[row[0]] = row[1][len('sha256='):]
    return hashes


def unpack(wheel : Path, target : Path, expect_version : str) -> None:
    """Verify ``wheel`` and place its ``pginstall`` tree under ``target``."""
    with zipfile.ZipFile(wheel) as archive:
        metadata = [n for n in archive.namelist() if n.endswith('.dist-info/METADATA')]
        found = None
        for line in archive.read(metadata[0]).decode().splitlines() if metadata else []:
            if line.startswith('Version:'):
                found = line.split(':', 1)[1].strip()
        if found is None or _major_minor(found) != _major_minor(expect_version):
            raise FetchError(f'the wheel carries PostgreSQL {found and _major_minor(found)}, '
                             f'but this tree is {_major_minor(expect_version)}')
        hashes = _record_hashes(archive)

        staging = Path(tempfile.mkdtemp(prefix='pginstall-', dir=target.parent if target.parent.exists() else None))
        try:
            for info in archive.infolist():
                if not info.filename.startswith(PREFIX) or info.is_dir():
                    continue
                relative = Path(info.filename)
                if '..' in relative.parts or relative.is_absolute():
                    raise FetchError(f'refusing a wheel member that would escape {PREFIX}: {info.filename}')
                data = archive.read(info)
                expected = hashes.get(info.filename)
                digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b'=').decode()
                if expected != digest:
                    raise FetchError(f'hash of {info.filename} does not match the wheel RECORD')
                out = staging / relative
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(data)
                mode = (info.external_attr >> 16) & 0o777
                out.chmod(mode if mode else 0o644)
            if not (staging / PREFIX / 'bin').is_dir():
                raise FetchError('the wheel has no pginstall/bin')
            destination = target / 'postgres_embedded'
            destination.mkdir(parents=True, exist_ok=True)
            final = destination / 'pginstall'
            if final.exists():
                shutil.rmtree(final)
            shutil.move(str(staging / PREFIX.rstrip('/')), str(final))
        finally:
            shutil.rmtree(staging, ignore_errors=True)


def ensure(root : Path, build_lib : Path, version : str, *, editable : bool,
           env : Optional[Mapping[str, str]] = None) -> str:
    """Make sure the build will contain the binaries.

    Returns ``'present'`` (the tree already has them), ``'skipped'`` (opted
    out) or ``'fetched'``. Raises FetchError on any failure.
    """
    env = os.environ if env is None else env
    if (Path(root) / 'src' / 'postgres_embedded' / 'pginstall' / 'bin').is_dir():
        return 'present'
    if env.get('POSTGRES_EMBEDDED_NO_FETCH') == '1':
        print('postgres-embedded: POSTGRES_EMBEDDED_NO_FETCH=1, building without binaries',
              file=sys.stderr)
        return 'skipped'

    system, machine = platform.system(), platform.machine()
    # A user may ask for the other PostgreSQL line; the wheel then comes from
    # that release, and is validated against it rather than the tree version.
    version = binary_version(version, env)
    source = wheel_source(version, system, machine, env)
    target = Path(root) / 'src' if editable else Path(build_lib)
    target.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix='postgres-embedded-fetch-'))
    try:
        wheel = work / 'release.whl'
        try:
            download(source, wheel)
        except urllib.error.HTTPError as error:
            if error.code != 404 or env.get('POSTGRES_EMBEDDED_BINARIES_URL'):
                raise FetchError(f'could not download {source}: {error}. {_HINT}')
            # An unreleased version (a branch install): the newest release will
            # do if it is the same PostgreSQL major.minor.
            latest = _latest_release_version()
            if _major_minor(latest) != _major_minor(version):
                raise FetchError(f'no release v{version} and the latest release is {latest}, '
                                 f'a different PostgreSQL. {_HINT}')
            print(f'postgres-embedded: no release v{version}; using binaries from v{latest}',
                  file=sys.stderr)
            download(wheel_source(latest, system, machine, {}), wheel)
        unpack(wheel, target, version)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return 'fetched'
