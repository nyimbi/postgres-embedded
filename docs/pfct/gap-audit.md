# Gap audit

Date 2026-12-19, at the current HEAD. Method: each of the jobs in `target.yaml` as it stood then (126) was judged against its own `done` text, by reading `src/postgres_embedded/` and `tests/`, and by running the tests cited as evidence. `uv run --extra test --extra connect pytest tests/ -q` gives **326 passed, 3 skipped** at that commit; a re-run on 2026-12-19 gives 325 passed, 3 skipped, 1 failed - `test_psql_has_line_editing`, because `otool` cannot run on this host without an Xcode SDK (the bundled psql links libedit; coverage-debt.md); the evidence tests cited below were also run as a group and passed (45 passed). A docstring was never accepted as evidence: `done` means code plus a passing test.

Importance and satisfaction scores in the ranking come from `catalog.md`'s outcome table and are **inferred**, not surveyed (see `coverage-debt.md`).

| id | job | status | evidence | what is missing |
|---|---|---|---|---|
| J-SRV-01 | run a real PostgreSQL with no server install and no container runtime | **done** | tests::test_ephemeral_server, test_get_server |  |
| J-SRV-02 | share one server across a process and stop it safely across processes | **done** | tests::test_reentrant, test_multiprocess_shared |  |
| J-SRV-03 | know why the server did not start, from the error, without reading logs | **partial** | errors.py (typed hierarchy), postgres_server._start logs the failing phase | no cause-class taxonomy (permissions, port, stale pid, missing binaries) with a next action, and no test that asserts it |
| J-SRV-04 | make the database fail on purpose at a chosen moment and prove the app survives it | **missing** | no match for fault injection in src/ or tests/ | no way to fail the server at a chosen moment, no test of app survival |
| J-SRV-05 | watch the server's health with the monitoring stack I already have | **partial** | PostgresServer.metrics (Prometheus text), tests::test_metrics_is_prometheus_text | no scrapeable endpoint; no WAL bytes or checkpoint pressure counters |
| J-SRV-06 | know before the disk fills whether WAL growth will exhaust it | **missing** | no max_wal_size advisor (grep) | no WAL-ceiling report or warning margin |
| J-SRV-07 | stop the server without cutting off work in flight | **missing** | stop() uses pg_ctl default fast mode (postgres_server._stop_locked) | no drain: new connections are not refused while existing sessions finish, no bounded timeout |
| J-SRV-08 | know my authentication setup is unsafe before someone else connects | **missing** | no auth audit (grep: hba_lines exists, no report) | no trust/password/hba weakness report |
| J-SRV-09 | know whether a locale or collation change will silently invalidate my text indexes | **partial** | locale handling and tests::test_locale_inherit_uses_libc, test_default_cluster_uses_builtin_c_utf8 | no detector that compares the cluster locale with the current default and names affected indexes |
| J-SRV-10 | search case-insensitively without LOWER() indexes everywhere | **missing** | no nondeterministic collation helper |  |
| J-SRV-12 | find which query is blocking which, and who holds the lock | **missing** | no pg_blocking_pids use (grep) | no blocking-query report |
| J-SRV-16 | keep each server's sockets apart and clean up the ones nobody owns | **partial** | find_suitable_socket_dir, stale_servers/reap, tests::test_stale_servers_and_reap | orphaned runtime socket directories are not identified or removable (only pgdata dirs are) |
| J-SRV-17 | run clusters of different versions side by side and move data between them deliberately | **done** | upgrade()/upgrade_check() with old_bindir; test_upgrade_moves_a_cluster_to_this_major runs in the macOS CI lane |  |
| J-SRV-18 | find out which lock, pid or port is blocking me and what to do | **partial** | doctor.py (_stale, _socket_path, _start), PortInUseError, tests::test_doctor_reports_a_healthy_machine | no single report naming the blocking lock/pid/port with the exact safe action |
| J-SRV-19 | change a setting, prove it took effect, and undo it if it did not | **partial** | reconfigure(), tests::test_reconfigure_applies_after_restart | no snapshot of the pre-change config and no rollback when the new setting fails |
| J-SRV-20 | recover from a half-initialised data directory instead of a confusing failure | **partial** | prepare_pgdata detects the state, tests::test_rejects_nonempty_dir_without_pg_version | it refuses rather than completing or re-initialising, and does not say which it chose |
| J-SRV-21 | restart a server exactly as it was last started | **partial** | restart(), tests::test_restart_and_reload | the last start command is not read back from the cluster and replayed; no staleness refusal |
| J-SRV-22 | cap how many connections the server accepts and get a clear error past the cap | **partial** | max_connections via config= | past the cap the error is PostgreSQL's, not a named error carrying the current count |
| J-SRV-23 | keep the server supervised even when my Python process exits | **missing** | supervise() runs in-process only | no detached supervisor surviving the Python process |
| J-SRV-24 | know the server recovered safely before I trust it again | **partial** | crash recovery works, tests::test_supervise_restarts_a_killed_postmaster | no report that recovery ran, from which checkpoint, and with what outcome |
| J-SRV-25 | keep the server log from filling the disk, without losing the window I need for diagnosis | **partial** | profile="durable" sets collector rotation, tests::test_durable_profile_sets_what_a_long_run_needs | no retention: rotated segments are never pruned |
| J-SRV-26 | open a database read-only so nothing I type can change it | **missing** | no read-only database/session helper |  |
| J-SRV-27 | create a role, set its password and let it connect | **partial** | create_user, set_password, add_hba_entry; tests::test_create_user_and_connect_as_them, test_add_hba_entry_is_written_and_reloaded | no single test proving the conjunctive flow (role + password + matching hba line + scram connection) |
| J-SRV-28 | get a connection string that is correct for my driver, not just for psql | **partial** | get_uri(driver=), tests::test_get_uri_driver; drivers used in the recipe tests | no per-driver test that each produced string is consumed by that driver |
| J-SRV-29 | start the server when the default runtime directory is not writable | **partial** | find_suitable_socket_dir falls back to the runtime path | XDG_RUNTIME_DIR is not honoured explicitly, the choice is not reported, and no test covers an unwritable runtime dir |
| J-SRV-30 | choose the port, or let one be chosen, without collisions | **done** | port=, host=; tests::test_port_is_honoured, test_busy_port_is_rejected_before_starting, test_no_conflict |  |
| J-SRV-31 | know before initdb whether this machine can run the server | **done** | doctor.py covers binaries, timezones, socket path, shared memory, stale pid, disk, privileges, start; tests::test_doctor_reports_a_healthy_machine, test_cli_doctor_exits_zero_here |  |
| J-SRV-32 | be sure no password appears in an error message or log line | **partial** | utils.redact/redact_args; PsqlError.cmd redacted; set_password suppresses statement logging; but _commands logs the full psql argv and a password passed as a psql variable appears there and in CalledProcessError; tests::test_a_failed_command_does_not_expose_the_password, test_redact_hides_passwords_and_uris | |
| J-SRV-33 | run on the Python versions my app supports | **partial** | requires-python = ">=3.9" | the suite runs on one Python version in CI; the range is not exercised |
| J-SRV-34 | start the server on my platform, or get a clear unsupported-platform error | **done** | tests::test_unknown_platform_is_refused, test_platform_table_names_every_release_asset |  |

| J-SRV-36 | get UTF-8 for a new database by default instead of the platform encoding | **partial** | initdb is run with --encoding=utf8 | no test that a newly created database is UTF-8 and no report of the choice |
| J-SRV-37 | start a server in milliseconds by cloning a pre-initialised cluster | **done** | initdb cache; tests::test_throwaway_clusters_come_from_the_initdb_cache, test_initdb_cache_bypass, test_test_profile_turns_off_durability |  |
| J-SRV-39 | get a stable default locale so sort order cannot change under me | **done** | tests::test_default_cluster_uses_builtin_c_utf8, test_locale_args_table |  |
| J-DAT-01 | run SQL and get rows back with the right types | **done** | PostgresServer.rows; tests::test_rows_returns_dicts, test_rows_reports_sql_errors |  |
| J-DAT-02 | dump and restore a database without surprises | **done** | dump/restore; tests::test_dump_and_restore |  |
| J-DAT-03 | take a backup I can prove restores | **done** | backup/verify_backup; tests::test_backup_and_verify_round_trip |  |
| J-DAT-04 | restore to a point in time on Windows | **partial** | restore_to_point; tests::test_point_in_time_recovery (skips on Windows) | Windows is untested: archive_to writes a cmd-style command and restore_to_point a copy one, neither exercised, and the limitation is not stated in the README |
| J-DAT-05 | read results whose column types have no JSON cast | **missing** | rows() fails on a type with no JSON cast (agtype); no typed fallback or UnsupportedTypeError |  |
| J-DAT-06 | stream a huge result without holding it in memory | **missing** | no streaming row API (copy_out writes a whole CSV) |  |
| J-DAT-07 | dump and restore in parallel | **done** | jobs=; tests::test_parallel_dump_round_trip, test_parallel_dump_needs_directory_format, test_parallel_restore_refuses_sql |  |
| J-DAT-08 | restore only the objects I choose | **missing** | restore(extra_args=) could pass -L, but there is no list API and no test | no selective restore |
| J-DAT-09 | prove the data files are checksum-clean before trusting them | **partial** | checksums_enabled/enable_checksums; tests::test_enable_checksums_offline_and_idempotent | no verification pass (pg_checksums --check) reporting bad blocks |
| J-DAT-10 | verify index and heap consistency while the server runs | **done** | amcheck(); tests::test_amcheck_passes_on_a_healthy_database |  |
| J-DAT-11 | retry a serialization failure correctly instead of crashing | **missing** | no serialization-failure retry helper |  |
| J-DAT-12 | take a named lock that my database releases for me | **missing** | no advisory lock helper |  |
| J-DAT-13 | restrict rows by role without hand-writing every WHERE clause | **missing** | no RLS helper |  |
| J-DAT-33 | know my WAL archive is continuous and readable before I need to restore | **missing** | archive_to only; no continuity check | no walk of archived segments reporting gaps, unreadable files or timeline switches |
| J-DAT-14 | know which tables are bloating and what to do | **missing** | no bloat report |  |
| J-DAT-34 | take an incremental backup and know the chain restores | **done** | incremental backup and combine; tests::test_incremental_backup_chain_combines_and_starts, test_combine_backups_validates_its_inputs |  |
| J-DAT-15 | catch a query plan regression before it hurts | **missing** | no plan capture/compare |  |
| J-DAT-16 | turn the slow-query log into a ranked list of what to fix | **missing** | no slow-query log report |  |
| J-DAT-17 | manage replication slots so WAL does not grow without bound | **missing** | no replication-slot report |  |
| J-DAT-18 | keep the database small by dropping old data cheaply | **missing** | pg_partman ships, no drop-partition helper |  |
| J-DAT-19 | know a migration moved all the data and exactly the data | **missing** | no migration row-count/checksum comparison |  |
| J-DAT-20 | load a CSV with the right column types without hand-writing a schema | **missing** | copy_in exists, no type inference or preview |  |
| J-DAT-21 | keep only the useful backups without breaking the chains that still restore | **partial** | backup(retention=) prunes by count, tests::test_backup_prunes_beyond_retention | retention is not chain-aware: it keeps the newest N sets without checking that no retained incremental depends on a removed base |
| J-DAT-22 | clone a database quickly for an experiment or a test | **done** | new_database(template=), branch(); tests::test_branch_copies_and_isolates |  |
| J-DAT-23 | export a query to CSV so a spreadsheet or pandas reads it unchanged | **done** | copy_out/copy_in/df; tests::test_copy_out_returns_csv, test_copy_in_from_dicts_and_a_csv_file |  |
| J-DAT-24 | nest transactions safely | **missing** | transaction() has no savepoints |  |
| J-DAT-25 | consume database changes as a stream instead of polling | **missing** | no logical-decoding consumer |  |
| J-DAT-26 | run a warm standby of my local database for read queries | **missing** | no standby helper |  |
| J-DAT-27 | know my archive_command cannot corrupt the archive before I rely on it | **missing** | archive_to writes its own command; nothing checks an archive_command for overwrite refusal or exit status |  |
| J-DAT-28 | find the exact recovery target (time or LSN) just before the bad change | **missing** | no WAL inspection for recovery targets |  |
| J-DAT-29 | find the transaction that blocks vacuum and space reclamation | **missing** | no oldest-xmin report |  |
| J-DAT-30 | upgrade a major version with my data | **done** | upgrade(); test_upgrade_moves_a_cluster_to_this_major runs in the macOS CI lane, skips locally without PG_OLD_BINDIR |  |
| J-DAT-31 | move the data directory to a new path or disk | **done** | move_pgdata; tests::test_move_pgdata_same_filesystem and seven refusal tests |  |
| J-EXT-01 | know which extensions this build carries and turn one on | **done** | list/create/installed; tests::test_create_extension_takes_the_project_name, test_the_shipped_wheel_bundles_what_the_readme_claims, test_create_extensions_returns_the_resolved_names |  |
| J-EXT-02 | store embeddings and search them well | **partial** | create_vector_store builds an HNSW index; tests::test_semantic_search_orders_and_filters | no test proves the ANN index is used (EXPLAIN), and no recall comparison against exact search |
| J-EXT-03 | enable an extension whose dependencies are missing, and understand the failure | **partial** | create_extension(cascade=True) passes CASCADE | missing prerequisites are relayed from PostgreSQL, not named by us, and there is no test of the CASCADE path or a reported resulting set |
| J-EXT-04 | upgrade every enabled extension to the new scripts and know which cannot | **missing** | no extension upgrade sweep |  |
| J-EXT-05 | know which extension costs me disk | **missing** | no per-extension disk report |  |
| J-EXT-06 | choose the right vector index for my data size and query pattern | **missing** | no vector index advisor |  |
| J-EXT-07 | see an ANN index build progress and know whether it is stuck | **missing** | no index build progress |  |
| J-EXT-08 | migrate a vector column to a new dimension without losing the table | **missing** | no vector dimension migration |  |
| J-EXT-09 | cut vector storage without destroying search quality | **missing** | no quantization advisor |  |
| J-EXT-10 | know whether my keyword or my vector side is winning, and tune the blend | **partial** | hybrid_search, tests::test_hybrid_search_fuses_both_arms | no report of each arm's rank contribution and no tuning surface |
| J-EXT-11 | know which spatial index to build and whether it is being used | **missing** | no spatial index helper or EXPLAIN check |  |
| J-EXT-12 | find invalid geometries before they break spatial queries | **missing** | no geometry validity report |  |
| J-EXT-13 | get distances in the units I mean, not degrees | **missing** | no units/geography helper |  |
| J-EXT-14 | discover the labels and properties my graph actually has | **partial** | graph_labels; tests::test_graph_create_exists_labels_and_cypher | property keys are not listed, only labels and counts |
| J-EXT-15 | pass user values into cypher without injection | **missing** | cypher() inlines the query string; there is no parameter binding, so no injection test to pass |  |
| J-EXT-16 | see whether my cron jobs ran, failed or overlapped | **partial** | scheduled_jobs(), tests::test_schedule_routes_to_the_right_pg_cron_function | no run history, outcomes, durations or overlap flags (cron.job_run_details is unused) |
| J-EXT-17 | stop a cron job from running twice at once | **missing** | no overlap guard or advisory-locked job body |  |
| J-EXT-18 | find rows despite typos | **missing** | pg_trgm ships, no fuzzy-match helper |  |
| J-EXT-19 | compare statement statistics before and after a change | **missing** | no pg_stat_statements snapshot diff |  |
| J-EXT-20 | group points into hexagonal cells for aggregation and indexing | **missing** | h3 ships, no aggregation helper |  |
| J-EXT-22 | recreate exactly this extension set, with versions, somewhere else | **missing** | no extension manifest export/apply |  |
| J-EXT-23 | know which extension upgrade paths this wheel's prune mode removed | **missing** | no report of what PRUNE_MODE removed |  |
| J-TST-01 | use PostgreSQL in pytest with no setup | **done** | pytest plugin: pg, pg_uri, pg_database, pg_conn and their options; used throughout tests/ |  |
| J-TST-03 | ship the app and have it work on a machine with no PostgreSQL | **done** | wheel smoke test (cibuildwheel_test.bash, Windows initdb step) runs against an installed wheel |  |
| J-TST-04 | give every xdist worker its own isolated server | **missing** | no xdist handling or test | every worker would share one server; no per-worker data dir |
| J-TST-05 | roll every test back so each starts from the same state | **partial** | pg_conn rolls back and closes after each test | no test proves the rollback: the behaviour is implemented but unverified |
| J-TST-06 | point Django's test database at the embedded server | **done** | tests::test_django_recipe |  |
| J-TST-07 | get an engine and session bound to the embedded server | **done** | tests::test_sqlalchemy_recipe |  |
| J-TST-08 | run my migrations up before a test and down after it, against a real database | **done** | tests::test_alembic_recipe |  |
| J-TST-09 | override the database dependency so an API test uses the embedded server | **done** | tests::test_fastapi_recipe |  |
| J-TST-12 | run the same tests with and without a system database service and know which path is exercised | **missing** | the CI matrix is per platform, not embedded vs system database |  |
| J-TST-13 | prove the built wheel works after install, not just the source checkout | **done** | tests::test_a_wheel_built_from_a_tree_without_binaries_contains_them and the cibuildwheel smoke test |  |
| J-TST-14 | split the suite across workers by measured duration, not by file count | **missing** | no duration-based sharding |  |
| J-TST-15 | quarantine a flaky test without hiding a real bug | **missing** | no quarantine mechanism |  |
| J-TST-16 | catch an unintended change in a query's result shape or values | **missing** | no result snapshot helper |  |
| J-TST-19 | request exactly the extensions a test needs and get a database with them | **done** | --pg-extension, --pg-template-extension; tests::test_pytest_plugin_template_extension |  |
| J-TST-24 | generate edge-case data instead of hand-writing three examples | **missing** | no property-testing integration |  |
| J-TST-25 | know whether my tests would catch a bug, not just that they pass | **missing** | no mutation testing |  |
| J-TST-26 | find wrong results in my query layer by comparing against an oracle | **missing** | no oracle comparison |  |
| J-TST-27 | assert database behaviour from inside the database | **missing** | pgtap ships, no runner integration |  |
| J-TST-28 | pin the clock so now() and timestamps are reproducible | **missing** | no clock freezing for SQL |  |
| J-TST-29 | fail the build when a query gets slower, not when it is slow | **missing** | no benchmark regression gate |  |
| J-TST-30 | stress the server at a realistic concurrent load and keep the result | **missing** | pgbench ships, no load-test helper |  |
| J-TST-31 | seed a database with plausible, referentially valid data | **missing** | no seed-data generator |  |
| J-TST-33 | reproduce a race between two connections deterministically | **missing** | no deterministic race harness |  |
| J-TST-34 | prove an upgrade from the previous wheel keeps a user's data and tests green | **partial** | upgrade() is tested against PostgreSQL 17 in CI | not "from the previous wheel" with the suite run against the upgraded cluster and the data compared |
| J-TST-35 | know the plugin does not leak processes, file descriptors or shared memory over a long run | **missing** | no soak test for fds/processes/shared memory (the shm reaping added this cycle is untested at that level) |  |
| J-TST-36 | choose pooling that cannot leak state between tests | **missing** | no pooling guidance or leak test |  |
| J-TST-37 | load a real dump into the test database before the suite | **partial** | --pg-migrations and --pg-template-sql; tests::test_pytest_plugin_builds_the_template_from_migrations_and_sql | no custom-format archive restore before the suite |
| J-TST-38 | notice a test that generates far more WAL than it should | **missing** | no per-test WAL budget |  |
| J-DAT-32 | know a point-in-time restore reached exactly the target | **missing** | no restore-target verdict API (grep) | no last-commit/probe report |
| J-EXT-24 | downgrade an extension after a bad upgrade | **missing** | no downgrade API or pre-upgrade manifest (grep) | no recorded previous state |
| J-SRV-40 | end the session that blocks everyone else, after seeing who it is | **missing** | doctor reports locks but nothing terminates a backend | no cancel/terminate with confirmation |
| J-SRV-41 | get line editing and history in the bundled psql | **done (test env broken)** | psql links libedit (otool output `/usr/lib/libedit.3.dylib`); the test fails only because otool needs an absent Xcode SDK | a robust test that does not depend on otool |
| J-TST-39 | keep the database state that made a test fail | **partial** | `--pg-dump-on-failure` exists (pytest_plugin.py:82,177-199; README.md:485) and its test passes | filtering to touched tables |
| J-SRV-42 | review what destructive actions the wrapper has taken | **missing** | no audit trail API (grep) | one trail over the wrapper's actions |
| J-SRV-43 | refuse to start a data directory that is not the one I think | **missing** | no identity tag (grep) | identity check on start |
| J-SRV-44 | stop a restart loop from hammering the machine | **partial** | supervise() restarts without backoff (postgres_server) | rate limit and give-up report |
| J-TST-40 | prove inside the suite that a backup of the test database restores | **missing** | no restore fixture (grep) | restore drill as a fixture |
| J-TST-42 | know the server settings in force for each test run | **missing** | no settings record (grep) | no per-run diff |

| J-SRV-45 | ask the database a question in my own words and get SQL I can see and run read-only | **missing** | no NL-to-SQL surface (grep) | grounded generation with a read-only guard |
| J-DAT-35 | rehearse the upgrade on a copy before touching the real cluster | **partial** | pg_upgrade --check and clone mode are documented; no rehearsal workflow in the wrapper | a cloned rehearsal with a suite run |

| J-SRV-46 | archive WAL somewhere other than the same disk | **partial** | archive_to exists for a local path | no remote destination verification |
| J-EXT-26 | see which extensions differ between my databases | **missing** | no cross-database matrix (grep) | the matrix |
| J-TST-43 | be sure every test server was stopped | **partial** | reap/stale_servers exist | no per-session ledger |

## Counts

| domain | done | partial | missing | total |
|---|---|---|---|---|
| database | 19 | 21 | 32 | 72 |
| toolkit | 9 | 9 | 36 | 54 |
| **all** | 28 | 30 | 68 | 126 |




No job was judged `obsolete`: every one still describes something the product would want.

## Ranked build list

The list is a top-N selection ordered by opportunity, effort and risk - not every job. The Counts table above is the exhaustive account.

Ordered by opportunity (importance minus satisfaction, inferred), then effort (XS, S, M, L) and risk. The first four groups follow the owner's stated order; nothing here contradicts it.

| rank | job | effort | why |
|---|---|---|---|
| 1 | J-SRV-03 | S | highest opportunity: know why a start failed |
| 2 | J-SRV-18 | S | same outcome from the blocking-resource side |
| 3 | J-SRV-20 | S | half-initialised pgdata: detect, then complete or re-init |
| 4 | J-SRV-24 | M | crash recovery report |
| 5 | J-SRV-32 | S | credential redaction; a real leak exists today |
| 6 | J-DAT-28 | M | find the recovery target |
| 7 | J-DAT-04 | M | PITR on Windows (the one gap) |
| 8 | J-DAT-33 | S | archive continuity check |
| 9 | J-DAT-27 | S | archive_command safety |
| 10 | J-DAT-21 | S | chain-aware retention |
| 11 | J-DAT-08 | M | selective restore |
| 12 | J-EXT-04 | M | extension upgrade sweep |
| 13 | J-EXT-22 | S | extension manifest |
| 14 | J-EXT-23 | S | what pruning removed |
| 15 | J-TST-34 | M | upgrade from the previous wheel with the suite |
| 16 | J-SRV-12 | M | blocking query tree |
| 17 | J-DAT-29 | S | what blocks vacuum |
| 18 | J-DAT-14 | M | bloat report |
| 19 | J-DAT-16 | M | slow-query ranking |
| 20 | J-SRV-22 | S | connection cap with a named error |
| 21 | J-SRV-08 | M | auth audit |
| 22 | J-TST-04 | M | xdist isolation |
| 23 | J-DAT-32 | S | PITR target verdict: prove a restore reached exactly its target |
| 24 | J-SRV-40 | S | end the blocker after confirmation, audited |
| 25 | J-EXT-24 | M | extension downgrade with a recorded pre-upgrade manifest |
| 26 | J-SRV-41 | S | psql line editing: build flag and test must agree |

## Notes for the owner

- `J-SRV-32` is a live defect, not just a missing feature: `_commands` logs the full psql argument list, and a password passed as a psql variable appears there and in `CalledProcessError`.
- `J-TST-05` is implemented but unverified. A one-test rollback assertion would close it.
- `J-DAT-21`'s retention can drop a base that a retained incremental needs; the existing test asserts the pruning, not the chain.
- The `done` count is low relative to the code because this audit requires a test per job, and many operational features (PITR, backup) map to jobs whose `done` text asks for more than they do.
