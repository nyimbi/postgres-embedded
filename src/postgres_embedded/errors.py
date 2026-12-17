"""Exceptions raised by this package.

Each one subclasses the builtin exception it replaces, so existing
``except ValueError`` / ``except FileNotFoundError`` code keeps working while
new code can be specific::

    try:
        pg.create_extension('timescaledb')
    except postgres_embedded.ExtensionNotBundledError:
        ...
"""

from typing import Optional


class EmbeddedPostgresError(Exception):
    """Base class for every error this package raises deliberately."""


class NotBuiltError(EmbeddedPostgresError, FileNotFoundError):
    """The bundled PostgreSQL binaries are missing from this checkout."""


class UpgradeRequiredError(EmbeddedPostgresError, RuntimeError):
    """The pgdata belongs to a different PostgreSQL major version."""


class ExtensionNotBundledError(EmbeddedPostgresError, ValueError):
    """An extension name does not match anything in the wheel."""


class PortInUseError(EmbeddedPostgresError, ValueError):
    """A requested TCP port is already bound."""


class BackupVerificationError(EmbeddedPostgresError, RuntimeError):
    """pg_verifybackup found a physical backup damaged or incomplete."""
