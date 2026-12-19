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
