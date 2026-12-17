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

try:
    from setuptools.command.bdist_wheel import bdist_wheel as _bdist_wheel
except ImportError:  # setuptools < 70.1
    from wheel.bdist_wheel import bdist_wheel as _bdist_wheel


class BinaryDistribution(Distribution):
    def has_ext_modules(self) -> bool:  # noqa: D401 — setuptools hook
        return True


class bdist_wheel(_bdist_wheel):
    def finalize_options(self) -> None:
        super().finalize_options()
        self.root_is_pure = False

    def get_tag(self):
        _python, _abi, plat = super().get_tag()
        return "py3", "none", platform_tag(plat)


setup(
    distclass=BinaryDistribution,
    cmdclass={"bdist_wheel": bdist_wheel},
)
