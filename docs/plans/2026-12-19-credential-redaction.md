# Plan: credential redaction (J-SRV-32)

Date 2026-12-19. Spec: `docs/specs/2026-12-19-credential-redaction.md`.

## Files

| File | Change |
|---|---|
| `src/postgres_embedded/utils.py` | `redact(text)`, `redact_args(argv)` and the compiled patterns |
| `src/postgres_embedded/postgres_server.py` | `psql()` raises `PsqlError(..., redact_args(args), ...)` |
| `src/postgres_embedded/_commands.py` | log `redact_args(full_command_line)`; on failure raise a `CalledProcessError` with the redacted argv |
| `tests/test_api_surface.py` | pure redaction tests |
| `tests/test_embedded_postgres.py` | the end-to-end leak test |

## APIs (validated against the codebase)

- `redact(text: str) -> str` in `utils.py`, alongside the other pure helpers
  (`PostmasterInfo`, `DiskList`, `find_suitable_port`).
- `redact_args(argv: Iterable[object]) -> List[str]`: stringifies each element
  and redacts it, keeping the length so a sanitised argv still reads.
- `PsqlError(returncode, cmd, output, stderr)` already accepts any `cmd`;
  `postgres_server.psql` currently passes `args`.
- `_commands.command` already has `full_command_line` in scope for both the
  log call and the `except` branch.

The patterns:

```python
_KEY = re.compile(r'(?i)\b(password|passwd|pwd|secret|token)\b(\s*[=:]\s*)([^\s,;)]+)')
_URI = re.compile(r'(?i)\b(postgres(?:ql)?(?:\+\w+)?://[^:/@\s]+:)([^@\s]+)(@)')
```

Order matters: the URI rule runs first, then the key rule, so a URI's password
is not double-processed as `password=` text.

## Named tests

1. `test_redact_hides_passwords_and_uris` (pure): the measured strings,
   `-v password=x`, `PGPASSWORD=x`, `postgresql://u:x@h/db`,
   `postgresql+psycopg2://u:x@h/db`; and that ordinary text is untouched
   (`max_connections=100`, `port=5432`, `pgdata=/tmp/x`).
2. `test_redact_args_keeps_the_shape`: `['psql', '-v', 'password=x']` becomes
   `['psql', '-v', 'password=***']` (same length).
3. `test_a_failed_command_does_not_expose_the_password` (server): the measured
   `set_password('no_such_role', ...)` case; assert the secret is absent from
   `str(exc)`, `repr(exc)`, `exc.cmd` and `pg.log_text()`, while `exc.cmd` still
   names `psql`.

## Reuse map

`PsqlError` (already hides the command line in `__str__`), the `caplog`-style
capture used in `test_start_failure_log`, and `get_server()` for the live case.

## Rollback

One commit. The helpers are additive; the two call-site changes are one line
each and can be reverted independently.

## Review

Round 1 changes: the draft put the regexes in `_commands.py`, but `utils.py` is
where the other pure helpers live and it is importable without the binaries.
Also dropped a proposed `RedactedError` wrapper, which would have changed the
exception type.

Round 2 changes: added `test_redact_args_keeps_the_shape` after noticing that
redacting each element independently would turn `['-v', 'password=x']` into
`['-v', 'password=***']` only if the key rule sees the whole element, which it
does. Re-checked the non-goal: `get_uri()` is untouched, and the test asserts it
still returns a usable connection string so a future "fix" cannot quietly
break connections. (A cluster with trust auth has no password in its URI, so
the assertion is about the string working, not about carrying a secret.)
