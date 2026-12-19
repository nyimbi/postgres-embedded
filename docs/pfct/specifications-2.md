# Full capability specifications (part 2)

Companion to `specifications.md`; merged into it after the next foundation review. Same eight-part form.

---

## J-DAT-08 Restore only the objects I choose

- **The problem, with evidence.** A full restore into a live database overwrites what I did not want to touch. pg_restore can take a list file (`-L`) to select objects (archived pg_restore page), but writing that file from table names by hand is error-prone.
- **The user and the moment.** A developer recovering one table from yesterday's dump into the current database.
- **The experience.** `pg.restore(dump, tables=["orders", "order_lines"], confirm=True)` generates the list file from the archive's table of contents (matching table names and their indexes/constraints/sequences), restores exactly those, and returns the objects created. `pg.restore_plan(dump)` shows what a selection would include before doing it. Edge cases: a table not in the archive (named, nothing restored), a dependency outside the selection (the sequence or type - included automatically and reported), conflicts with existing objects (reported per object, with `--clean` offered only on confirmation).
- **Acceptance criteria.** A list file selects objects, and the restore creates exactly them.
- **The metric and target.** Objects created equal to the selection (100%); extra objects created (0).
- **Non-goals.** Does not decide what to restore, and does not restore into a database it was not given.
- **Technical design.** `pg_restore -l` to read the TOC, a generated list file, `pg_restore -L -d target`, a before/after catalog diff.
- **Open questions.** Should the selection also accept schemas and functions?

## J-SRV-36 Get UTF-8 for a new database by default

- **The problem, with evidence.** On Windows the default encoding of a new database can be the platform's, so non-ASCII text is stored in another encoding and comparisons or dumps surprise the user (pgserver issue #2 asks for utf8 as default).
- **The user and the moment.** A Windows developer creating their first database with `new_database()`.
- **The experience.** `new_database(name)` creates with `ENCODING 'UTF8' TEMPLATE template0` unless asked otherwise, and the returned info names the encoding. `pg.info()` reports the server's default encoding and the database's. Edge cases: a cluster whose locale cannot support UTF-8 (the create fails with PostgreSQL's error, explained), a caller asking for another encoding (honoured), a template with a different encoding (template0 used so the choice is possible).
- **Acceptance criteria.** A new database is UTF-8 unless the caller asks otherwise, and the choice is reported.
- **The metric and target.** Default creations that are UTF-8 (100%); non-ASCII round-trip (passes).
- **Non-goals.** Does not change existing databases' encoding.
- **Technical design.** `CREATE DATABASE ... ENCODING 'UTF8' TEMPLATE template0`; read back from `pg_database`.
- **Open questions.** Should the cluster's default be changed at initdb instead (locale='C.UTF-8', encoding=utf8)?

## J-EXT-19 Compare statement statistics before and after a change

- **The problem, with evidence.** pg_stat_statements accumulates per normalized statement (archived page), but comparing two moments by hand is easy to get wrong: counters are cumulative, statements re-normalize, and a restart resets them.
- **The user and the moment.** A developer who just changed a query or an index, asking "did it help?".
- **The experience.** `with pg.stat_snapshot() as snap:` captures; `snap.diff()` returns per statement: calls, total time, mean time, rows, and the delta, sorted by total time saved or lost, with the query text. `snap.save(path)`/`load` make a snapshot survive a restart. Edge cases: a restart between snapshots (the diff says counters reset, not negative), a statement seen only in one snapshot (shown as new/disappeared), the extension absent (named, with how to enable it).
- **Acceptance criteria.** A snapshot is taken, the change applied, another taken, and the top movers reported.
- **The metric and target.** Top movers by total time between snapshots; statements matched across restarts (100%).
- **Non-goals.** Does not parse the log (J-DAT-16) and does not reset the statistics by itself.
- **Technical design.** `pg_stat_statements` rows keyed by `queryid` with `query` text; deltas guarded against counter resets.
- **Open questions.** Should the report weight by rows as well as time?

## J-TST-07 Get an engine and session bound to the embedded server

- **The problem, with evidence.** SQLAlchemy tests need an engine URL, a session with commit/rollback semantics and a teardown that does not leave connections. The embedded server's URI is unusual (a Unix socket in a query parameter), and getting it wrong produces a confusing connection error (archived SQLAlchemy engine page).
- **The user and the moment.** An ORM developer adding the first database test.
- **The experience.** `pg_engine` (a session-scoped engine from `pg_uri`), `pg_session` (a function-scoped session rolled back at teardown unless committed), and `pg_metadata` (create_all on the test database). Edge cases: a test that commits (the data stays only in its database, dropped after), a failed session (rolled back, the error propagated), the URI for TCP vs socket (both exercised), the engine disposed at session end (connections after: 0).
- **Acceptance criteria.** `create_engine(pg_uri)` yields a working engine; a session fixture commits and rolls back.
- **The metric and target.** Connections surviving teardown (0); tests passing on both socket and TCP URIs.
- **Non-goals.** Does not replace pytest-django (J-TST-06) and does not run migrations (J-TST-08).
- **Technical design.** `create_engine(pg_uri, poolclass=NullPool)` or a rolled-back connection (J-TST-36), a sessionmaker, `metadata.create_all`.
- **Open questions.** Is NullPool or a single rolled-back connection the better default for speed?

---

## J-DAT-09 Prove the data files are checksum-clean before trusting them

- **The problem, with evidence.** A crash or a bad disk can corrupt a page silently; PostgreSQL 18 turns data checksums on by default, but a cluster from an older install may not have them, and nothing verifies them for you (archived pg_checksums page).
- **The user and the moment.** An operator after an unclean shutdown or before restoring a backup, deciding whether the files can be trusted.
- **The experience.** `pg.verify_checksums()` stops the server if running, runs `pg_checksums --check`, restarts it, and returns a verdict with bad blocks (relation, block, expected/found checksum) and the run time; `pg.enable_checksums()` does the enabling variant with its rewrite warning. Edge cases: a cluster without checksums (named, and the enable offered), a server it cannot stop (refused, nothing run), a bad block (listed, and the affected relation named), a huge cluster (progress reported, cancellable).
- **Acceptance criteria.** A checksum verification over the stopped cluster reports ok or the bad blocks.
- **The metric and target.** Verdict ok or bad blocks named (target: ok); run time on a 100 MB cluster measured.
- **Non-goals.** Does not repair corruption (amcheck reports, restore replaces), and does not run on a live server.
- **Technical design.** `pg_checksums --check` on a stopped cluster; parse its output; restart in a finally block.
- **Open questions.** Should a bad block automatically suggest the newest backup that predates it?

## J-DAT-10 Verify index and heap consistency while the server runs

- **The problem, with evidence.** A crash can leave an index inconsistent with its heap; `amcheck` verifies btree structure and heap/index agreement without a rebuild (archived amcheck page: `bt_index_check`, `bt_index_parent_check`, `verify_heapam`).
- **The user and the moment.** An operator after a crash, or before trusting a restored backup, when a full REINDEX is expensive.
- **The experience.** `pg.amcheck(tables=None)` runs `bt_index_check` (fast) or `bt_index_parent_check` (thorough, heavier) on each btree index and `verify_heapam` where available, returning per relation: index, verdict, first failing block, and the recommendation. `thorough=True` selects the parent check. Edge cases: a non-btree index (skipped, named), a hot standby (read-only, allowed), a corrupt relation (named with the block, and the run continues), a table without indexes (reported as such).
- **Acceptance criteria.** amcheck reports ok or names the failing relation and block.
- **The metric and target.** Relations checked and a verdict per relation; false negatives (a corrupt relation reported ok) target 0.
- **Non-goals.** Does not repair: a corrupt index is dropped and rebuilt by the operator, after the verdict.
- **Technical design.** `SELECT bt_index_check(index => c.oid, heapallindexed => true)` per btree index from `pg_index`/`pg_am`, `verify_heapam` per table.
- **Open questions.** Is `heapallindexed` affordable by default on a large table?

## J-EXT-11 Know which spatial index to build and whether it is being used

- **The problem, with evidence.** Spatial queries are slow without a GiST index, and an index that does not match the operator used is never chosen by the planner (archived PostGIS data-management page documents the spatial index and operators).
- **The user and the moment.** A developer whose bounding-box or distance query scans a million rows.
- **The experience.** `pg.spatial_index_advisor(table, column, query)` runs EXPLAIN on the query, reports whether a spatial index is used, proposes the index (GiST on geometry, with the operator class for the column type) when absent, creates it on request, and re-runs EXPLAIN to show the plan change. Edge cases: a geography column (different index type), an existing but unused index (reported, with the reason - operator or type mismatch), a query that cannot use an index (reported as such, not silently indexed).
- **Acceptance criteria.** A GiST index exists, EXPLAIN shows it used for the query, and the operator class matches the operator.
- **The metric and target.** Index used after the advisor (target yes); sequential scan rows before/after (reported).
- **Non-goals.** Does not tune PostGIS parameters and does not change the query.
- **Technical design.** `EXPLAIN (ANALYZE, BUFFERS)` before and after, `CREATE INDEX ... USING gist`, `pg_opclass` to check the class.
- **Open questions.** Should the advisor also consider BRIN for very large, ordered tables?

## J-EXT-22 Recreate exactly this extension set, with versions, somewhere else

- **The problem, with evidence.** An app's behaviour depends on the extension versions; a colleague's database or CI has different ones. `CREATE EXTENSION ... VERSION` can pin a version (archived page), but nobody records the set for you.
- **The user and the moment.** A developer reproducing a bug on another machine, or a CI job that must match production.
- **The experience.** `pg.extension_manifest()` returns `{database: [{name, version, schema}]}`; `pg.apply_extension_manifest(manifest, confirm=True)` creates each extension at its version, reports the ones it cannot (version not available in this wheel), and never downgrades without an explicit flag. Edge cases: a version the wheel lacks (named), an extension already present at another version (reported, `downgrade=True` needed), a database that does not exist (named).
- **Acceptance criteria.** A manifest is exported, and applying it elsewhere reproduces the set or names the impossible ones.
- **The metric and target.** Extensions reproduced / manifest entries (target 100%); impossible ones named (target all).
- **Non-goals.** Does not carry extension data (a dump does), and does not install extensions the wheel lacks.
- **Technical design.** `pg_extension` joined with `pg_available_extension_versions`; `CREATE EXTENSION ... VERSION ... SCHEMA ...`.
- **Open questions.** Should the manifest include the extension's schema ownership?

---

## J-EXT-13 Get distances in the units I mean, not degrees

- **The problem, with evidence.** On a geometry column in SRID 4326, `ST_Distance` returns degrees, and a developer reads it as metres (archived PostGIS data-management page documents the geometry and geography types and their operators).
- **The user and the moment.** A developer measuring "within 5 km" and getting 0.04 as an answer.
- **The experience.** `pg.distance_check(table, geom_col, sample=100)` samples pairs, computes both a geometry distance and a geography distance (or a projected one), and reports the ratio and the CRS; a query helper `pg.distance_m(geom_a, geom_b)` returns metres for a geographic CRS by casting to geography (or transforming to the local UTM zone, chosen and stated). Edge cases: a projected CRS (units are the CRS's, reported), mixed SRIDs (refused with both named), points outside any UTM zone (geography fallback, stated).
- **Acceptance criteria.** The query uses geography or a projected CRS, the units are stated in the result, and a degree-based distance is flagged.
- **The metric and target.** Degree-based distances flagged (target 0 unflagged); unit label present in every result (target 100%).
- **Non-goals.** Does not reproject stored data, and does not choose a CRS for the user silently.
- **Technical design.** `ST_Distance(geography, geography)` or `ST_Transform` to the UTM zone from the centroid; `Find_SRID`/`ST_SRID` to read the CRS.
- **Open questions.** Is geography distance accurate enough for the target's use, or is the projection worth the extra step?

## J-TST-25 Know whether my tests would catch a bug, not just that they pass

- **The problem, with evidence.** Coverage counts lines executed, not faults caught. Mutation testing changes the code and checks whether a test fails (archived mutmut README).
- **The user and the moment.** A developer about to trust a green suite on the database helpers.
- **The experience.** `pg.mutation_score(paths, timeout=...)` runs mutmut (or an equivalent) over the given modules, returns the score, the surviving mutants (file, line, mutation, the test that should have killed it), and refuses to run on a dirty tree. Edge cases: a mutant that makes the suite hang (timeout, counted as survived with a reason), a module with no tests (score 0, said), equivalent mutants (marked by the user, excluded).
- **Acceptance criteria.** Mutations of the helper are killed by the tests, and survivors are listed.
- **The metric and target.** Mutation score per helper (reported); surviving mutants (listed, each triaged).
- **Non-goals.** Does not generate tests, and does not run in CI by default (too slow).
- **Technical design.** mutmut's cache and results DB, a wrapper that maps mutants back to source lines, a pinned test command.
- **Open questions.** Which timeout distinguishes "survived" from "hung"?

## J-DAT-14 Know which tables are bloating and what to do

- **The problem, with evidence.** Dead tuples accumulate; autovacuum may lag; the disk grows without data growth. `pgstattuple` measures dead tuples and free space (archived page), `pg_stat_user_tables` has the last autovacuum, and `age(datfrozenxid)` bounds wraparound (archived vacuum page).
- **The user and the moment.** An operator whose data directory doubles in a month.
- **The experience.** `pg.bloat_report(limit=20)` returns per table: live and dead tuple estimates, table and index bytes, last vacuum/autovacuum, wraparound age, and a ranked recommended action (`vacuum`, `analyze`, `reindex`, `repack`). `pg.run_bloat_action(table, action, confirm=True)` runs the chosen one and reports the before/after sizes. Edge cases: no pgstattuple extension (fall back to statistics estimates, said), a huge table (sampled, said), a table locked by a long transaction (the action waits with a lock timeout and reports the holder).
- **Acceptance criteria.** A report lists dead tuples, last autovacuum, wraparound risk and the recommended action per table, and can run the action on request.
- **The metric and target.** Tables ranked with an action (target 100%); wraparound age margin reported in millions of XIDs; bytes reclaimed after an action (measured).
- **Non-goals.** Does not schedule vacuum (pg_cron does), and does not run a destructive action without confirmation.
- **Technical design.** `pgstattuple` where available plus `pg_stat_user_tables`, `age(datfrozenxid)`; actions as VACUUM/ANALYZE/REINDEX (pg_repack named as the online alternative).
- **Open questions.** Should the report also estimate the time an action would take from table size?

## J-SRV-28 Get a connection string that is correct for my driver

- **The problem, with evidence.** libpq accepts a URI, a keyword DSN and a socket host query parameter; SQLAlchemy accepts a different URL grammar (archived engine page), and a wrong form produces an obscure driver error.
- **The user and the moment.** A developer wiring a new app or ORM to the embedded server.
- **The experience.** `pg.get_uri(driver="psycopg")`, `pg.get_dsn()`, `pg.get_url(driver="sqlalchemy|django|asyncpg")` return the canonical forms, and `pg.test_connection(form)` actually connects with the matching driver when it is installed, reporting which one was used. Edge cases: a driver not installed (the string is returned, the test skipped with the reason), a socket path with spaces (percent-encoded for the URL forms, quoted for the DSN), a password containing special characters (encoded, with a test).
- **Acceptance criteria.** The DSN/URI for each supported driver form is produced and actually used by that driver in a test.
- **The metric and target.** Driver forms exercised by the real driver (target 5 of 5 when installed); encoding round-trips (target 100%).
- **Non-goals.** Does not install drivers.
- **Technical design.** Quote and percent-encode per driver; `psycopg.connect`, `sqlalchemy.create_engine` and `dj_database_url`-style parsing for the tests.
- **Open questions.** Which driver forms must work without the extra dependency installed?

---

## J-SRV-19 Change a setting, prove it took effect, and undo it if it did not

- **The problem, with evidence.** A setting change can be silently ineffective (a misspelled name, a setting that needs a restart, a value rejected at reload), and the old value is gone once edited. `ALTER SYSTEM` writes `postgresql.auto.conf`; `SHOW` reads the effective value (archived settings page).
- **The user and the moment.** An operator tuning `shared_buffers` or `max_connections` before a load.
- **The experience.** `pg.reconfigure({"max_connections": 200})` snapshots the current effective values and the auto.conf, applies the change, reloads or restarts as the setting requires, reads the effective value back, and returns a change record (requested, effective, restart needed, previous). If the server fails to start, the snapshot is restored and the failure reported. Edge cases: a setting requiring a restart (declared), an invalid value (the server's error, nothing changed), a setting not visible in SHOW (named), concurrent edits to postgresql.conf outside the wrapper (reported as a conflict).
- **Acceptance criteria.** The pre-change config is snapshotted, the setting applied, the effective value read back, and a failure restores the snapshot.
- **The metric and target.** Effective value after apply = requested (target 100%); rollback restores the snapshot byte-identically (target 1).
- **Non-goals.** Does not tune values for the user.
- **Technical design.** `SHOW`/`pg_settings` (pending_restart), `ALTER SYSTEM SET`, `pg_reload_conf`, restart when needed, a rollback on failure.
- **Open questions.** Should the snapshot live in the data directory or the runtime directory?

## J-EXT-09 Cut vector storage without destroying search quality

- **The problem, with evidence.** `float4` vectors dominate disk; pgvector offers `halfvec` and `bit` types that trade precision for size (archived pgvector page), but the recall loss is invisible unless measured.
- **The user and the moment.** A developer whose vector table fills the disk.
- **The experience.** `pg.quantization_report(table, column, k=10)` measures recall@k of halfvec and bit against the float4 baseline on sampled queries, reports the storage saving per option, and `pg.convert_vector_column(..., to="halfvec", confirm=True)` performs the additive migration (new column, backfill, index, swap) with the measured recall loss attached. Edge cases: too few rows to measure (reported), an existing index (rebuilt, time reported), binary quantization destroying recall (reported, not recommended).
- **Acceptance criteria.** A quantization choice is offered with its measured recall loss.
- **The metric and target.** Recall loss in percentage points at the chosen option, measured before the storage win is taken.
- **Non-goals.** Does not change the embedding model.
- **Technical design.** `halfvec(3)`/`bit(n)` casts, exact vs approximate ordering for recall, index rebuild per type.
- **Open questions.** Is recall measured against exact float4 order the right ground truth after the model changes?

## J-DAT-22 Clone a database quickly for an experiment or a test

- **The problem, with evidence.** Dump and restore of a large database takes minutes; `CREATE DATABASE ... TEMPLATE` copies files quickly but needs no connections to the source (archived template-databases page).
- **The user and the moment.** A developer needing two states of the same data at once.
- **The experience.** `pg.clone_database(source, target)` chooses template cloning when the source is idle, else a dump/restore (announced), and returns which path it took and the seconds. Edge cases: an active source (dump path, said), an existing target (refused or dropped only with confirmation), a template with a different encoding (named).
- **Acceptance criteria.** An independent copy exists and changes to it do not touch the original.
- **The metric and target.** Writes to the copy visible in the original (target 0); clone time in seconds per path.
- **Non-goals.** Does not clone across servers.
- **Technical design.** `CREATE DATABASE target TEMPLATE source` when idle, `pg_dump -Fd | pg_restore -j` otherwise.
- **Open questions.** What counts as idle enough for template cloning?

## J-TST-30 Stress the server at a realistic concurrent load and keep the result

- **The problem, with evidence.** A single-threaded timing says nothing about concurrency; pgbench provides a scripted workload with TPS and latency (archived pgbench page), but a result without the server's settings is not reproducible.
- **The user and the moment.** An operator before a release, wanting a number to compare with the last one.
- **The experience.** `pg.benchmark(clients=10, seconds=30, scale=1)` runs pgbench (init if needed), returns TPS, latency average and p95, and writes a record with the server settings (shared_buffers, fsync, max_connections), the machine, and the pgbench parameters. `pg.benchmark_history()` lists past records so a regression is visible.
- **Acceptance criteria.** pgbench runs a workload at stated clients/duration, and latency and TPS are recorded with the settings.
- **The metric and target.** TPS and p95 latency at stated parameters; the settings recorded with each result (target 100%).
- **Non-goals.** Does not tune the server for the load.
- **Technical design.** `pgbench -i -s N`, `pgbench -c C -T T -P`, parse the output; a YAML record per run.
- **Open questions.** Which workload script should be the default (builtin or a custom one)?

---

## J-SRV-04 Make the database fail on purpose and prove the app survives

- **The problem, with evidence.** Applications are rarely tested against a database that dies mid-query; a `kill -9` in a shell script has no steady-state assertion and no reproducibility (archived Principles of Chaos Engineering: define a steady-state hypothesis, inject real-world events, measure).
- **The user and the moment.** A developer whose app must handle a database restart (a laptop sleep, a crash) and who has only happy-path tests.
- **The experience.** `with pg.fault("kill_at_checkpoint"):` or `pg.inject_fault("kill_postmaster", when="mid_query")` kills the postmaster at a named point; the caller's code runs and must observe the documented exception (`OperationalError`), then `pg.recover()` restarts and reports the recovery verdict. Named points: `start`, `mid_query`, `checkpoint`, `crash` (immediate stop). Edge cases: the fault fires while a transaction is open (the transaction is gone - asserted), the app retries and succeeds after recovery, the fault never fires (the context manager reports it, so a test cannot pass vacuously).
- **Acceptance criteria.** The server dies at the chosen point, the app sees the documented error, and recovery succeeds.
- **The metric and target.** Injection points that produce the documented error and recover (target 3 of 3); silent non-injection (target 0).
- **Non-goals.** Does not simulate network partitions or disk corruption (Toxiproxy and OSDI-style tools do), and never runs against a production directory.
- **Technical design.** `pg_ctl -m immediate stop` or a `kill -9` of the postmaster pid at a hook point, a marker file written by the hook, a recovery start with a probe query.
- **Open questions.** Should the injected fault be recorded as an event in the server log for later analysis?

## J-SRV-24 Know the server recovered safely before I trust it again

- **The problem, with evidence.** After a crash the server replays WAL to a consistent state, but the user sees a wall of log lines and cannot tell whether recovery completed or stopped at corruption (archived crash-consistency paper: assumptions are often wrong, so recovery must be checked empirically).
- **The user and the moment.** An operator after a power loss or a `kill -9`, before letting the app reconnect.
- **The experience.** `pg.start_and_verify()` starts the server, parses the recovery lines, and returns `{recovered: bool, last_checkpoint: LSN, replay_end: LSN | None, outcome: "complete" | "stopped" | "failed", detail}` plus a probe query result. `pg.recovery_report()` reads the log of the last start. Edge cases: a normal start (recovered true, nothing replayed), recovery stopped at corruption (outcome stopped, the offending LSN named, and the server is left stopped), archive replay needed but the archive incomplete (named gap, points at J-DAT-33).
- **Acceptance criteria.** The server starts, recovery is reported (whether it ran, the last checkpoint, the outcome), and a query answers.
- **The metric and target.** Crash cases with recovery reported and the checkpoint named (target 3 of 3).
- **Non-goals.** Does not repair corruption: it reports, and the restore jobs recover.
- **Technical design.** Parse `redo starts at`, `last completed transaction was at log time`, `redo done` lines; `pg_controldata` for the state; a probe `SELECT 1`.
- **Open questions.** Which log lines are stable across PostgreSQL minors?

## J-DAT-29 Find the transaction that blocks vacuum and space reclamation

- **The problem, with evidence.** Dead tuples cannot be reclaimed while an older transaction can still see them; `pg_stat_activity` exposes each backend's transaction start and xmin (archived monitoring page), but the reasoning from them to "who blocks vacuum" is left to the operator.
- **The user and the moment.** An operator whose table is bloated and whose `VACUUM` reclaims nothing.
- **The experience.** `pg.vacuum_blockers()` computes the xmin horizon from `pg_stat_activity` (plus `pg_prepared_xacts`, replication slots and standby feedback where present), and lists each backend holding it back with pid, user, state, age in seconds and SQL; it names the oldest and explains the consequence (dead tuples not removable below that xmin). Ending the blocker is J-SRV-40's job, not this report's. Edge cases: a prepared transaction (listed, with the action to commit/rollback), a logical slot holding WAL and xmin (listed with J-DAT-17's report), no blocker (explicit "vacuum is not blocked; the table may simply be small").
- **Acceptance criteria.** The oldest xmin holder is named with its SQL, age and duration, and the consequence is stated.
- **The metric and target.** Xmin holders named (target 100%); blocking age in seconds reported; false "not blocked" verdicts (target 0).
- **Non-goals.** Does not terminate without confirmation and does not run VACUUM FULL.
- **Technical design.** `pg_stat_activity.backend_xmin`, `xact_start`, `pg_prepared_xacts`, `pg_replication_slots.xmin`, `pg_stat_get_db_xact_commit`-style helpers where present; the horizon as the minimum.
- **Open questions.** Does a hot standby's feedback appear on the primary reliably enough to report?

## J-EXT-10 Tune the hybrid search blend with evidence

- **The problem, with evidence.** Hybrid search merges a keyword ranking and a vector ranking; the weights decide which wins, and a fixed 50/50 is never revisited. Reciprocal rank fusion (SIGIR 2009) is a standard rule that is robust to incomparable scores.
- **The user and the moment.** A developer whose search results "feel wrong" and who cannot say which side is at fault.
- **The experience.** `pg.hybrid_report(queries, labels)` runs both sides, shows each side's rank contribution (how often each side's top-k is in the relevant set), and evaluates RRF (k=60) against weighted fusion for a grid of weights, reporting nDCG per rule. `pg.hybrid_search(q, weights=..., rule="rrf")` then applies the chosen rule. Edge cases: one side returning nothing (the other ranks, said), a query with no labels (excluded from nDCG, said), the vector side unavailable (keyword only, said).
- **Acceptance criteria.** A report shows each side's rank contribution and a blended ranking with a stated fusion rule.
- **The metric and target.** nDCG on a labelled set (reported); rank contribution per side (target both non-zero).
- **Non-goals.** Does not embed documents (the vector job does) and does not change the keyword analyser.
- **Technical design.** Two ranked lists, RRF `sum(1/(k+rank))`, weighted score fusion, nDCG@k.
- **Open questions.** Should k in RRF be tuned or fixed at 60?

---

## J-SRV-20 Recover from a half-initialised data directory

- **The problem, with evidence.** A process killed during initdb leaves a directory that is neither empty nor a cluster; the server refuses it with a confusing error and users delete it by hand (possibly with data in it).
- **The user and the moment.** A developer whose first start was interrupted, seeing "directory is not a database cluster".
- **The experience.** `pg.start()` inspects the directory first: empty (init), complete (start), partial (no PG_VERSION, or PG_VERSION without a catalog, or a lock without a server) and either completes the init or re-initialises after moving the old contents to `<pgdata>.broken-<ts>` (never deleting), saying which. `pg.inspect_pgdata()` returns the classification with evidence. Edge cases: a directory with user files (never deleted, moved and reported), a PG_VERSION of another major (refused, upgrade path named), a live server (started), a read-only directory (named).
- **Acceptance criteria.** The next start detects the partial init and either completes or re-inits, saying which.
- **The metric and target.** Partial-init cases recovered with the action named (target 100%); data deleted without a move (target 0).
- **Non-goals.** Does not upgrade a different major and does not delete user files.
- **Technical design.** `PG_VERSION` presence and catalog check, an atomic rename of the broken tree, then initdb.
- **Open questions.** Should the broken tree be kept forever or expire?

## J-EXT-08 Migrate a vector column to a new dimension without losing the table

- **The problem, with evidence.** Changing the embedding model changes the dimension; `ALTER COLUMN TYPE vector(n)` rewrites the table and every index under an exclusive lock (archived pgvector page documents vector types and indexes).
- **The user and the moment.** A developer switching from a 768- to a 1024-dimension model with a live table.
- **The experience.** `pg.vector_migration(table, column, new_dim, index="hnsw")` plans and executes: add a new column, backfill (batched, resumable), build the index concurrently, then swap the names in one transaction, reporting downtime per step. `plan_only=True` returns the plan with the estimated rewrite and index build time from the current size. Edge cases: rows with NULL embeddings (kept, counted), an index that cannot build concurrently (named), insufficient disk (checked before starting).
- **Acceptance criteria.** The column is migrated with a plan that states the downtime, or a new column is filled beside the old one.
- **The metric and target.** Downtime seconds stated and measured; rows backfilled 100%; index rebuild time.
- **Non-goals.** Does not change the embedding model or delete the old column without confirmation.
- **Technical design.** Batched `UPDATE ... WHERE id BETWEEN`, `CREATE INDEX CONCURRENTLY`, one `ALTER TABLE ... RENAME COLUMN` transaction.
- **Open questions.** What batch size balances speed and bloat?

## J-TST-12 Run the same tests with and without a system database service

- **The problem, with evidence.** A CI run that only exercises the embedded server never checks it is equivalent to a stock one; GitHub Actions service containers are the documented way to attach a real database, and a matrix can run both (archived workflow syntax page).
- **The user and the moment.** A maintainer deciding whether the embedded server can replace the service container.
- **The experience.** `pg.ci_matrix_note()` writes, per CI leg, whether it used the embedded server or a service container and the PostgreSQL version; the test session records it in a small report the workflow can upload. Edge cases: a service container without a health check (named as flaky risk), different versions between legs (the report says which), the embedded leg on Windows and the container leg on Linux (matrix names them).
- **Acceptance criteria.** The workflow declares a matrix and each leg states whether it used the embedded server or the service container.
- **The metric and target.** Matrix legs and pass rate per leg (target 100%); the embedded and container results comparable (same suite, same version).
- **Non-goals.** Does not provision containers (CI does).
- **Technical design.** A matrix in the workflow, an env var read by the plugin, a JSON record per leg.
- **Open questions.** Should the job fail when the two legs disagree on a test?

## J-DAT-15 Catch a query plan regression before it hurts

- **The problem, with evidence.** A new index, a minor upgrade or a statistics change can make a plan worse without failing a test. pgMustard analyses plans heuristically (archived project), and PostgreSQL's EXPLAIN shows estimated versus actual rows - the estimate error is the signal.
- **The user and the moment.** A developer after a schema or version change, asking "did this query get worse?".
- **The experience.** `pg.plan_baseline(queries, path)` records `EXPLAIN (FORMAT JSON, ANALYZE, BUFFERS)` per query; `pg.plan_diff(path)` reports changed plan nodes, the estimate error factor (actual/estimated rows), and the time and buffer deltas, ranked. Edge cases: a query that fails now (reported as broken, not removed), nondeterministic plans (compared structurally), a missing baseline (recorded, not failed).
- **Acceptance criteria.** Plans for a saved query set are captured before and after, and a changed plan is reported with both plans.
- **The metric and target.** Plan changes reported with both plans; estimate error factor per changed query; regressions ranked first.
- **Non-goals.** Does not tune the queries or the server.
- **Technical design.** EXPLAIN JSON parsed to a node tree, a structural diff, a baseline file keyed by query hash.
- **Open questions.** Which node changes are noise (row estimate jitter) versus signal (scan type, join order)?

---

## J-SRV-42 Review what destructive actions the wrapper has taken

- **Problem and evidence.** A data directory or backup can disappear through a wrapper call, and the server log shows SQL, not the wrapper's own actions (PostgreSQL logs statements and errors; the wrapper's confirmations are separate).
- **User and moment.** An operator after something was deleted, asking what happened and who confirmed it.
- **Experience.** `pg.action_trail(days=7)` returns records `{time, action, target, confirmed, actor_user, before, after}` from a JSONL ledger under the runtime directory, newest first, filterable by action. Destructive actions append before and after entries. Edge cases: no ledger (explicit "nothing recorded yet"), a truncated line (skipped with a count), a target outside the data dir (recorded as given).
- **Acceptance.** A chronological trail lists every destructive action with time, actor, command, confirmation and before/after summary.
- **Metric and target.** Destructive actions present in the trail / actions taken: 100%.
- **Non-goals.** Does not undo an action and does not record read-only calls.
- **Technical design.** A `_ledger()` helper called by delete/restore/prune paths; append-only JSONL; a lock for concurrent writers.
- **Open questions.** Should the ledger be part of the backup so it survives the data dir?

## J-SRV-43 Refuse to start a data directory that is not the one I think

- **Problem and evidence.** A copied or stale directory starts silently under pg_ctl, which only knows the path it was given (archived pg_ctl page); pg_controldata prints the cluster's system identifier and state.
- **User and moment.** A developer with two similar data directories, or a moved cluster.
- **Experience.** On init, a small `PFCT_CLUSTER_ID` file records a UUID. On start, the id is read and compared with the expected one (from the server handle or an argument); a mismatch raises `WrongCluster(expected, found, path)`. `pg.cluster_id(pgdata)` reports it, and `pg.adopt_cluster(pgdata, confirm=True)` records a new expectation after a move. Edge cases: an old cluster without an id (reported as unknown, adopted on confirmation), a copied directory (same id - the warning names the copy), a path that is a symlink (the real path is reported).
- **Acceptance.** A mismatched identity is refused with both identities named, and a moved cluster still starts after adoption.
- **Metric and target.** Wrong-directory starts refused: 100%.
- **Non-goals.** Does not use the PostgreSQL system identifier as the tag (it is not stable across `initdb`).
- **Technical design.** A UUID file in the data dir; compare at `get_server`; adopt writes it.
- **Open questions.** Should the tag also be checked by the CLI?

## J-DAT-11 Retry a serialization failure correctly instead of crashing

- **Problem and evidence.** Under SERIALIZABLE, PostgreSQL aborts a transaction with a serialization failure that the client must retry (archived transaction-isolation page: the transaction must be retried from the beginning).
- **User and moment.** A developer using serializable isolation for a booking or counter, seeing an occasional error under load.
- **Experience.** `with pg.retrying(isolation="serializable", attempts=5):` runs the block, catching only the serialization failure SQLSTATE (40001) and the deadlock one (40P01) where documented, with exponential backoff and jitter, and re-raises anything else immediately. It reports attempts used. Edge cases: a non-retryable error inside (propagated at once), exhaustion (raises `RetriesExhausted(attempts, last_error)` with the history), a nested transaction (refused, one level).
- **Acceptance.** The transaction is retried with backoff up to a bound, and the final outcome is reported.
- **Metric and target.** Non-serialization errors retried: 0; retries before success bounded by the argument.
- **Non-goals.** Does not decide the isolation level for the user.
- **Technical design.** Catch by `sqlstate`, backoff `min(cap, base * 2**n) * random`, a fresh transaction per attempt.
- **Open questions.** Should the backoff be capped by a deadline instead of attempts?

## J-EXT-05 Know which extension costs me disk

- **Problem and evidence.** The wheel carries 57 extensions; their libraries and share files vary in size, and the extension's control file names the script and objects it installs (archived CREATE EXTENSION page), but nothing attributes bytes per extension.
- **User and moment.** An operator deciding which extension to drop from a custom build, or why the install is large.
- **Experience.** `pg.extension_footprint()` returns per extension `{name, library_bytes, share_bytes, total_bytes, installed_in: [dbs]}` by mapping the files named in the control file and SQL scripts to the extension, and a total that reconciles with the size of the install tree (unattributed bytes reported). Edge cases: an extension with no library (SQL-only), a shared library used by two extensions (attributed once, said), a file not claimed by any extension (unattributed bucket).
- **Acceptance.** A report lists the bytes per extension (library and share files).
- **Metric and target.** Attributed bytes / install-tree bytes reported; unattributed bucket named.
- **Non-goals.** Does not delete files and does not decide what to prune.
- **Technical design.** Parse `*.control` and `*.sql` for MODULE_PATHNAME references, `os.stat` the files, sum.
- **Open questions.** Should the report include extension-specific data sizes (e.g. PostGIS's share)?

## J-TST-38 Notice a test that generates far more WAL than it should

- **Problem and evidence.** A test that bulk-writes generates WAL, and `max_wal_size` bounds what accumulates between checkpoints (archived WAL configuration page) - but nothing attributes WAL to a test.
- **User and moment.** A developer whose suite got slow or whose disk filled during tests.
- **Experience.** A `pg_wal_budget` fixture records the WAL position before and after each test, attributes the bytes to the test, and fails one over a budget (`--pg-wal-budget=50MB`), listing the offenders at session end. Edge cases: a test that crashes the server (position unknown - reported, not attributed), parallel workers (per worker), a checkpoint during the test (the difference is still WAL generated, explained).
- **Acceptance.** WAL bytes before and after are compared, and a per-test budget fails the offender.
- **Metric and target.** Offenders over budget named: all.
- **Non-goals.** Does not tune `max_wal_size` and does not measure time (J-TST-29).
- **Technical design.** `pg_current_wal_lsn()` before/after, `pg_wal_lsn_diff`, per test node id.
- **Open questions.** What default budget is sane for a test suite?

## J-TST-42 Know the server settings in force for each test run

- **Problem and evidence.** A test failure that depends on a non-default `shared_buffers`, locale or `fsync` is not reproducible elsewhere, and `SHOW` reads one setting at a time (archived settings page).
- **User and moment.** A developer debugging "passes locally, fails in CI".
- **Experience.** The plugin writes `settings.json` per run: every `pg_settings` row that differs from the compiled default, plus the server version, locale and platform, and diffs it against the previous run's file, printing the differences at session start. Edge cases: first run (records, no diff), a setting changed mid-run (listed with the time), a huge settings list (only non-defaults kept).
- **Acceptance.** The effective settings are recorded per run with the server version and locale, and a difference from the last run is listed.
- **Metric and target.** Settings recorded per run: 1 file; differences listed: all.
- **Non-goals.** Does not change any setting.
- **Technical design.** `SELECT name, setting, source FROM pg_settings WHERE setting <> boot_val`, written to the runtime dir keyed by run id.
- **Open questions.** Should the record be attached to the failure report (J-TST-39)?

---

## J-SRV-45 Ask the database a question in my own words

- **Problem and evidence.** Writing SQL requires remembering the schema; a model can translate a question into SQL (DIN-SQL, CHASE-SQL, XiYan-SQL are the current line of work) but a raw chat has no schema grounding, runs anything, and shows no provenance.
- **User and moment.** A developer exploring an unfamiliar database, or an analyst who knows the question but not the table names.
- **Experience.** `pg.ask("which orders shipped late last month?")` returns `SQLQuery(sql, explanation, tables_used, confidence)` after grounding the prompt on the schema (tables, columns, types, comments, a few sample rows), and `pg.ask(..., run=True)` executes it inside a read-only transaction, returning rows plus the SQL it ran. `pg.explain_sql(sql)` shows the plan before running. Edge cases: an ambiguous question (returns two candidates with what each assumes), SQL that would write (refused by the read-only guard with the statement named), a hallucinated table (the validator rejects it, naming it), no model configured (a clear error naming the setting).
- **Acceptance.** A question becomes SQL with the schema grounded, the SQL is shown, and it runs read-only with the rows.
- **Metric and target.** Generated SQL shown before execution: 100%; writes attempted under the guard: 0; execution accuracy on a small labelled set: measured and reported.
- **Non-goals.** Does not run writes and does not replace a human reviewing the SQL (the SQL is always shown).
- **Technical design.** A schema prompt from information_schema plus pg_description; the model client configured by the environment (no endpoint baked in); a SQL parser/validator that checks the tables exist and the statement is a SELECT; execution under `default_transaction_read_only`.
- **Open questions.** Which model can the wheel assume is configured, and how is a local one selected?
