"""Packaging glue.

The wheel carries the PostgreSQL binaries under postgres_embedded/pginstall and
no compiled Python extension, so it must be tagged as a *platform* wheel
(``py3-none-<platform>``) rather than a pure-Python one — one wheel per
platform, valid for every CPython version. setuptools only does that for
distributions with extension modules, hence the two overrides below.
"""

import importlib.util
from pathlib import Path

from setuptools import Distribution, setup
from setuptools.command.build_py import build_py as _build_py


def _load_platform_tag():
    """platform_tag() from wheel_tag.py, loaded by path.

    An isolated build (``python -m build``) does not put the project root on
    sys.path, so a plain ``from wheel_tag import ...`` fails there even though
    the file is present.
    """
    spec = importlib.util.spec_from_file_location(
        'wheel_tag', Path(__file__).resolve().with_name('wheel_tag.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.platform_tag


platform_tag = _load_platform_tag()


def _load_fetch_binaries():
    spec = importlib.util.spec_from_file_location(
        'fetch_binaries', Path(__file__).resolve().with_name('fetch_binaries.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


fetch_binaries = _load_fetch_binaries()

try:
    from setuptools.command.bdist_wheel import bdist_wheel as _bdist_wheel
except ImportError:  # setuptools < 70.1
    from wheel.bdist_wheel import bdist_wheel as _bdist_wheel


class BinaryDistribution(Distribution):
    def has_ext_modules(self) -> bool:  # noqa: D401 — setuptools hook
        return True


class build_py(_build_py):
    """A tree without pginstall (a git checkout) gets the release binaries."""

    def run(self) -> None:
        try:
            fetch_binaries.ensure(
                Path(__file__).resolve().parent, Path(self.build_lib),
                self.distribution.get_version(), editable=bool(self.editable_mode))
        except fetch_binaries.FetchError as error:
            raise SystemExit(f'postgres-embedded: {error}')
        super().run()


class bdist_wheel(_bdist_wheel):
    def finalize_options(self) -> None:
        super().finalize_options()
        self.root_is_pure = False

    def get_tag(self):
        _python, _abi, plat = super().get_tag()
        return "py3", "none", platform_tag(plat)


setup(
    distclass=BinaryDistribution,
    cmdclass={"bdist_wheel": bdist_wheel, "build_py": build_py},
)
