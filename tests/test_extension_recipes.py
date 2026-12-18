"""Every bundled extension has a recipe in examples/recipes/extensions/, and
every recipe runs.

A recipe is a directory named after its extension, holding README.md and
recipe.py. recipe.py has ``run(pg, database)``,
which does a small realistic task in ``database`` and asserts on the result.
Optional module attributes: ``PRELOAD`` (libraries for
shared_preload_libraries), ``CONFIG`` (server settings such as wal_level) and ``SKIP_ON`` ({platform.system(): reason}).
"""

import importlib.util
import platform
from pathlib import Path

import pytest

import postgres_embedded

RECIPES = Path(__file__).resolve().parent.parent / 'examples' / 'recipes' / 'extensions'
NAMES = sorted(path.parent.name for path in RECIPES.glob('*/recipe.py'))


def _load(name):
    spec = importlib.util.spec_from_file_location(f'recipe_{name}', RECIPES / name / 'recipe.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope='module')
def servers():
    """One throwaway server per distinct PRELOAD set."""
    opened = {}

    def get(preload, config=()):
        key = (preload, config)
        if key not in opened:
            opened[key] = postgres_embedded.get_server(
                isolated=True, preload=list(preload) or None, config=dict(config) or None)
        return opened[key]

    yield get
    for server in opened.values():
        server.cleanup()


def test_every_bundled_extension_has_a_recipe(servers):
    available = {row['name'] for row in servers(()).rows(
        'select name from pg_available_extensions')}
    assert sorted(available - set(NAMES)) == [], 'extensions without a recipe'


@pytest.mark.parametrize('name', NAMES)
def test_extension_recipe(name, servers):
    module = _load(name)
    reason = getattr(module, 'SKIP_ON', {}).get(platform.system())
    if reason:
        pytest.skip(reason)
    assert (module.__doc__ or '').strip(), f'{name}/recipe.py needs a docstring saying what it is for'
    assert (RECIPES / name / 'README.md').read_text().strip(), f'{name}/README.md is missing'
    if not servers(()).rows('select 1 as x from pg_available_extensions where name = :\'n\'',
                            variables={'n': name}):
        pytest.skip(f'{name} is not bundled on this platform')
    config = tuple(sorted(getattr(module, 'CONFIG', {}).items()))
    pg = servers(tuple(getattr(module, 'PRELOAD', ())), config)   # order matters: kcache needs statements first
    with pg.new_database(prefix=f'recipe_{name}'[:40]) as db:
        module.run(pg, db.name)
