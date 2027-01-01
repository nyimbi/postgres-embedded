"""Exceptions raised by this package.

Each one subclasses the builtin exception it replaces, so existing
``except ValueError`` / ``except FileNotFoundError`` code keeps working while
new code can be specific::

    try:
        pg.create_extension('timescaledb')
    except postgres_embedded.ExtensionNotBundledError:
        ...
"""

import subprocess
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


class PsqlError(EmbeddedPostgresError, subprocess.CalledProcessError):
    """psql exited non-zero: a SQL error (exit 3), a failed connection (2) or a
    fatal psql error (1). The message carries psql's own error text.

    Also a :class:`subprocess.CalledProcessError`, so code that caught that
    before keeps working. The command line is left out of the message on
    purpose: its connection URI can carry a password.
    """

    def __init__(self, returncode : int, cmd, output : Optional[str] = None,
                 stderr : Optional[str] = None):
        subprocess.CalledProcessError.__init__(self, returncode, cmd, output, stderr)

    def __str__(self) -> str:
        detail = (self.stderr or '').strip()
        summary = f'psql exited with status {self.returncode}'
        return f'{summary}:\n{detail}' if detail else summary

    def __reduce__(self):
        return (type(self), (self.returncode, self.cmd, self.output, self.stderr))


class MigrationError(EmbeddedPostgresError, RuntimeError):
    """A migration that was already applied has been edited since."""


class ServerStartError(EmbeddedPostgresError, RuntimeError):
    """The server could not be initialised, started or made ready.

    Attributes:
        phase: ``'initdb'``, ``'start'`` or ``'readiness'``.
        cause: a short class of cause, e.g. ``'permissions'``.
        action: what to do next.
    """

    def __init__(self, phase : str, cause : str, action : str, detail : str = ''):
        self.phase = phase
        self.cause = cause
        self.action = action
        self.detail = detail
        message = (f'could not start the server: phase {phase}, cause {cause}. '
                   f'Next: {action}')
        if detail:
            message += f'\n{detail}'
        super().__init__(message)


class ConnectionCapError(EmbeddedPostgresError, RuntimeError):
    # A configured connection cap would be exceeded.

    def __init__(self, cap: int, current: int, *, database: str = 'postgres'):
        self.cap = cap
        self.current = current
        self.database = database
        super().__init__(
            f'connection cap exceeded: {current} active connection(s) >= cap {cap} '
            f'(database={database}). Refusing before opening another connection.')
