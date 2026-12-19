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
