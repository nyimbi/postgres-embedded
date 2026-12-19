# Plan: start-failure forensics (J-SRV-03, J-SRV-18)

Date 2026-12-19. Spec: `docs/specs/2026-12-19-start-failure-forensics.md`.

## Files

| File | Change |
|---|---|
| `src/postgres_embedded/errors.py` | add `ServerStartError(EmbeddedPostgresError, RuntimeError)` with `phase`, `cause`, `action` |
| `src/postgres_embedded/postgres_server.py` | `_classify_start_failure()`, raise `ServerStartError` from `ensure_pgdata_inited`, `_start` and `_wait_until_ready`; add `blockers()` |
| `src/postgres_embedded/doctor.py` | `_blockers()` check appended to the check list |
| `src/postgres_embedded/__init__.py` | export `blockers`, `ServerStartError` |
| `tests/test_embedded_postgres.py` | the four server tests below |
| `tests/test_api_surface.py` | the pure classification test |

## APIs (validated against the codebase)

- `ServerStartError(phase: str, cause: str, action: str, detail: str = '')`:
  subclasses `RuntimeError` (what `_start` raises today) and
  `EmbeddedPostgresError` (the package base), so existing `except RuntimeError`
  keeps working.
- `_classify_start_failure(detail: str) -> tuple[str, str]` returns
  `(cause, action)`, matched in this order: permissions, port/socket, lock or
  shared memory, disk, missing binaries, unknown.
- `blockers(pgdata: Optional[Path] = None, port: Optional[int] = None) -> List[Dict[str, str]]`
  reuses `PostmasterInfo.read_from_pgdata`, `stale_servers()` and
  `_port_is_free()`; nothing new talks to the OS.

## Named tests

1. `test_start_failure_names_phase_cause_and_action`: make `pgdata` unwritable
   (`chmod 500`, restored in `finally`), expect `ServerStartError` whose
   message contains `phase`, `permissions` and `Next:`.
2. `test_blockers_names_a_stale_postmaster_pid`: a `postmaster.pid` with a
   dead pid in `pgdata` yields a `stale postmaster.pid` entry with an action.
3. `test_blockers_names_a_live_postmaster`: against the running
   `tmp_postgres`, yields a `postmaster` entry, status `blocking`.
4. `test_blockers_names_a_port_in_use`: bind a socket, expect the port entry;
   after closing, expect none.
5. `test_blockers_lists_orphaned_clusters`: monkeypatch the ephemeral root, as
   `test_stale_servers_and_reap` does.
6. `test_classify_start_failure` (pure, in `test_api_surface.py`): one case per
   cause class, plus unknown.

## Reuse map

`PostmasterInfo.read_from_pgdata` and `is_running` (stale vs live),
`stale_servers()` (orphans), `_port_is_free()` (port), `_result()` in doctor
(report shape), `_quote_ident` (not needed here).

## Rollback

One commit. `ServerStartError` subclasses what was raised before, so reverting
is deleting the new class and restoring the `raise err` lines; `blockers()` and
the doctor check are additive and can be dropped independently.

## Review

Round 1 changes: the first plan wrapped the error inside `_commands.command()`,
which would have made the generated command callables know about start phases.
Moved to `postgres_server`, the only layer that knows a phase.

Round 2 changes: added the `finally` restore of permissions to test 1 (a
failing test used to leave an unwritable directory behind), and the pure
classification test, because the server-level test only reaches one cause
class. Re-validated every named API: all six exist with the signatures used.
