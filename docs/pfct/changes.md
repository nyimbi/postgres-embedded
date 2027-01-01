# PFCT changes (finish pass, 2027-01-01)

Branch: `pfct/finish-2027-01-01T09-19-51Z`

## Commits
- `d8c27b1` research: repair src-django-testing raw sha256 record.
- `a00b564` srv: report crash recovery verdict after an unclean start (J-SRV-24).
- `3f7ef15` srv: refuse half-initialized pgdata by default, allow explicit reinit (J-SRV-20).
- `0d627a0` srv: add archive command safety check and WAL archive continuity check (J-DAT-27, J-DAT-33).

## Code
- `src/postgres_embedded/postgres_server.py`: `recovery_report()`, `reinit_partial` (get_server/constructor), half-initialized pgdata refusal message, `check_archive_command()`, `check_wal_archive()`.
- `src/postgres_embedded/__init__.py`: export `check_wal_archive`.

## Tests
- `tests/test_embedded_postgres.py`: `test_recovery_report_after_unclean_shutdown`, `test_recovery_report_clean_start`, `test_half_initialized_pgdata_refused_then_reinit`, `test_archive_command_check_is_behavioral`, `test_wal_archive_continuity_reports_gaps_and_timelines`.

## PFCT artifacts
- `docs/pfct/invariants.yaml`: generated from target + gap audit; C-J-SRV-20/24 and C-J-DAT-27/33 updated to real evidence.
- `docs/research/sources.yaml`: corrected sha256 for `src-django-testing` raw archive.

## Not done
- Most missing/partial PFCT jobs remain (see `docs/pfct/gap-audit.md` / `docs/pfct/plan.md`).
- `pfct_check score` is not green (foundation review verdict not yet; plan/review structural requirements; open foundation issues).
- Full test suite not re-run in this pass.

## Follow-up (same pass)
- `9359c46` srv: add named connection-cap guard before opening a new connection (J-SRV-22). Adds `ConnectionCapError`, `connection_count()`, `check_connection_cap()`, `connect(..., cap=...)`. Test `test_connection_cap_refuses_before_connect` (logic verified; local SHM exhaustion prevented pytest initdb in one run).
- `e69f8cd` pfct: mark J-SRV-41 line-editing invariant with existing passing test (`test_psql_has_line_editing` passes).

## Full suite
- `uv run --extra test --extra connect pytest tests/ -q -p no:cacheprovider --timeout=120` => `362 passed, 3 skipped, 1 warning in 214.71s (0:03:34)` (2027-01-02).
- Fixed sidecar metadata regression that broke `pg_verifybackup`; affected verify tests pass after fix.
