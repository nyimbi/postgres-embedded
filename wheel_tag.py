"""Wheel platform tagging.

Without auditwheel repair a Linux wheel is tagged ``linux_x86_64``, which
claims nothing about glibc -- pip then installs it on systems where it cannot
run. The CI matrix knows which manylinux image it builds in and passes that as
``PG_MANYLINUX_TAG``, so the claim is stated instead of implied.
"""

import os


def platform_tag(default : str) -> str:
    """The platform tag to record, given the one bdist_wheel computed."""
    tag = os.environ.get('PG_MANYLINUX_TAG', '').strip()
    if tag and default.startswith('linux'):
        return tag
    return default
