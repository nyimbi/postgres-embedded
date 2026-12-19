# Spec: no credential in any error or log line (J-SRV-32)

Date 2026-12-19. Job J-SRV-32 (new), server domain.

## Goal

No password, and no connection URI carrying one, appears in an exception's
attributes or text, or in any log line this package writes.

## Measured substrate

With a server running and a role that does not exist:

```console
$ pg.set_password('no_such_role', 'hunter2-SECRET')
exception type : PsqlError
str(exc) leaks? : False
exc.cmd leaks? : True
log leaks?     : False
```

`PsqlError.__str__` already omits the command line, but `.cmd` keeps the full
argv, and that argv contains both `-v password=hunter2-SECRET` and the
connection URI (`-d postgresql://postgres:hunter2-SECRET@/...`). Anything that
logs `repr(exc)`, a traceback with locals, or `exc.cmd` leaks it. The generated
command callables in `_commands` are a second path: they log the whole argv at
INFO and re-raise `CalledProcessError`, whose `.cmd` is that argv too.

## Behaviour

1. `postgres_embedded.utils.redact(text)` masks credential-shaped values:
   `password=...`, `pwd=...`, `PGPASSWORD=...`, `token=...`, `secret=...`
   (case-insensitive, quoted or not), and the password inside a URI
   (`postgresql://user:secret@host` -> `postgresql://user:***@host`).
2. `redact_args(argv)` applies it element by element, so a sanitised argv can
   be logged or stored on an exception.
3. `PostgresServer.psql()` builds its `PsqlError` with the redacted argv, so
   `.cmd` is safe while the exit status, stdout and stderr (psql's own message,
   which never contains the password) are unchanged.
4. `_commands.command()` logs the redacted argv and, on failure, raises a
   `CalledProcessError` whose `.cmd` is redacted, chained to the original.
5. The server log is scanned, not filtered: the test asserts the password
   never reaches `pgdata/log` either.

## Acceptance criteria (from the job's `done` text)

A scan of the error and the server log finds no credential-shaped value,
including the DSN.

## Non-goals

- Not changing `get_uri()` or `get_dsn()`: they must return a working
  connection string, password included. Only *errors and logs* are scrubbed.
- Not scrubbing third-party drivers' exceptions, which this package does not
  construct.
- Not preventing PostgreSQL from logging statements when the user turns on
  `log_statement=all`; that is their setting and their server log.

## Review

Round 1 changes: the draft scrubbed only `password=`; the measurement shows the
URI is a second carrier, so URI redaction was added. It also proposed raising a
new exception type; that would break `except PsqlError`, so the existing type
is kept and only its `.cmd` is sanitised.

Round 2 changes: added `redact_args` for the argv list (a list element can be
`password=...` while the key is a separate element `-v`), and the `_commands`
path, which the first draft ignored because psql does not use it. The non-goal
about driver exceptions was added after checking that `connect()` raises
psycopg's own errors, which we cannot rewrite.
