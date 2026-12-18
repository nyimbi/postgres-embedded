"""Every bundled extension has a recipe in examples/recipes/extensions/, and
every recipe runs.

A recipe is a module named after its extension with ``run(pg, database)``,
which does a small realistic task in ``database`` and asserts on the result.
Optional module attributes: ``PRELOAD`` (libraries for
shared_preload_libraries) and ``SKIP_ON`` ({platform.system(): reason}).
"""

import importlib.util
import platform
from pathlib import Path

import pytest

import postgres_embedded

RECIPES = Path(__file__).resolve().parent.parent / 'examples' / 'recipes' / 'extensions'
NAMES = sorted(path.stem for path in RECIPES.glob('*.py') if not path.stem.startswith('_'))


def _load(name):
    spec = importlib.util.spec_from_file_location(f'recipe_{name}', RECIPES / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope='module')
def servers():
    """One throwaway server per distinct PRELOAD set."""
    opened = {}

    def get(preload):
        if preload not in opened:
            opened[preload] = postgres_embedded.get_server(
                isolated=True, preload=list(preload) or None)
        return opened[preload]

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
    assert (module.__doc__ or '').strip(), f'{name}.py needs a docstring saying what it is for'
    if not servers(()).rows('select 1 as x from pg_available_extensions where name = :\'n\'',
                            variables={'n': name}):
        pytest.skip(f'{name} is not bundled on this platform')
    pg = servers(tuple(getattr(module, 'PRELOAD', ())))   # order matters: kcache needs statements first
    with pg.new_database(prefix=f'recipe_{name}'[:40]) as db:
        module.run(pg, db.name)
