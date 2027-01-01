# PFCT plan (finish pass, 2027-01-01)

## Goal
Close the highest-value open PFCT jobs on the v19.0.0 codebase, keeping changes small, tested, and compatible.

## Baseline
- `main` released as `v19.0.0` (PyPI/GitHub published).
- Audit: `docs/pfct/gap-audit.md` (117 jobs audited at baseline; 28 done / 27 partial / 62 missing / 0 obsolete; 326 passed, 3 skipped).
- Completed before this pass: J-SRV-03, J-SRV-18, J-SRV-32, PG19 migration, armv7l/PG18 selection, shared-memory cleanup.

## Tranches (this pass)

### T1 - crash recovery verdict (J-SRV-24) [done]
- Add `PostgresServer.recovery_report()` reading server log + pg_controldata.
- Tests: clean start report; unclean SIGKILL then restart reports recovery/redo/ready and data intact.
- Evidence: `tests/test_embedded_postgres.py -k recovery_report`.

### T2 - half-initialized pgdata (J-SRV-20) [done]
- Default: refuse non-empty dir with no PG_VERSION with a clear "half-initialized" error.
- Explicit opt-in: `get_server(..., reinit_partial=True)` removes the partial dir and re-initializes (logged).
- Tests: refuse then reinit succeeds.
- Evidence: `tests/test_embedded_postgres.py -k half_initialized`.

### T3 - archive safety/continuity (J-DAT-27, J-DAT-33) [done]
- `check_archive_command()` behavioral simulation (copy fresh, refuse overwrite, fail on missing source).
- `check_wal_archive()` timeline-aware continuity/gap/unreadable/timeline-switch report.
- Evidence: `tests/test_embedded_postgres.py -k "archive_command_check or wal_archive_continuity"`.

## Remaining (not completed in this pass)
- J-DAT-28/J-DAT-04/J-DAT-21/J-DAT-08/J-DAT-32 (PITR target/retention/selective restore/Windows PITR).
- J-EXT-04/22/23/24 (extension upgrade sweep/manifest/prune report/downgrade).
- J-SRV-07/06/08/04/22/40/41 and other server/lifecycle gaps.
- J-TST-04/34/12/14/25/26 etc. and most missing jobs in gap-audit.
- Foundation review issues in `docs/pfct/review.yaml` remain open; `score` does not pass.

## Validation
- Targeted pytest for each tranche (pass).
- Full suite not re-run in this pass (baseline was green on v19.0.0 release); run before merge.

## Risks/decisions
- J-SRV-20: chose "refuse by default + explicit reinit_partial" (no silent deletion) because no owner decision was given; recorded in code/tests.
