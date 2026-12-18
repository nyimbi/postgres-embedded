# Feature catalog

Every job the product supports, through which affordances (this product is a library, CLI and pytest plugin: no screens), and every feature behind them. Kept current through the run.

Status today is read from the product's own documentation and code, not yet from executed checks: the check column names the check this run will write in step 3. A `works` here means "documented and code-read", not "proven".

## Positioning

For Python developers and data engineers who need a real PostgreSQL inside their own process or machine, against the alternatives of a system install or a Docker container: postgres-embedded is the one embedded PostgreSQL that carries the full extension stack (57 extensions, PostGIS/AGE/pgvector/h3/pg_cron) **and** the operational lifecycle (backup that restores, PITR, major upgrade, supervision). The reason to believe it: the wheel contains the actual server binaries, and every operational claim is meant to be proven by executing it, not by listing it.

## North star and metric tree

**North star:** database-backed jobs completed by a user inside their own process, with no external server and no container runtime.

Inputs that drive it (each feature's success metric moves one):

- `time_to_ready`: seconds from `import` to a connectable URI.
- `extensions_enabled`: extensions actually created and used per session.
- `restores_verified`: backups whose restore was executed before it was needed.
- `test_sessions_without_setup`: pytest sessions using the fixtures with no server installed.
- `setup_failures_per_1000_starts`: starts that end in an error (the negative input).

## Business model

Open source, Apache-2.0, no pricing evidence archived. The plausible models (paid support, a hosted CI database, sponsored platform builds) are recorded as unvalidated: no source prices this market, and the landscape note says so. Nothing here commits the product to one.

## Assumptions to test

| # | Assumption | Evidence today | How it is tested | If wrong |
|---|---|---|---|---|
| A1 | Users value a no-Docker, no-install route | pgserver users report unprivileged-start failures; Testcontainers documents the Docker requirement | usage of the pytest fixtures on CI runners without Docker | the container route is the real benchmark and the extension set is the only edge |
| A2 | The extension breadth differentiates | pgserver ships only pgvector, embedded-postgres contrib+pgvector | which extensions users actually enable (needs telemetry, absent) | extension work drops in priority |
| A3 | Operators of long-running servers are the same buyer as test-suite developers | no evidence yet | whether backup/upgrade/supervise jobs are used at all | the operations surface is over-built for the buyer |
| A4 | pip-only distribution is enough | PyPI publication pending (HANDOFF) | installs after publication | packaging/delivery becomes a plan item |

## Segments

| Segment | Who | Job in one line | Decides to buy? |
|---|---|---|---|
| Test-suite developers | Python devs writing pytest suites | use real PostgreSQL in tests with no setup | they choose the dependency |
| App packagers | devs shipping a desktop/CLI app | ship the database inside the app | they choose the dependency |
| Notebook / RAG users | data people | vector, text and graph in one process | they choose the dependency |
| Small single-node operators | dev/ops running one service | a real server with backups and supervision | often the same person |
| CI maintainers | teams running pipelines | a database on a runner with no Docker | they choose the runner image |

## Outcome table (importance and satisfaction)

Importance (1-10) and satisfaction with today's alternatives (1-10) are **inferred** from the archived research and this repository's docs; no survey exists. An outcome is an opportunity when importance is high and satisfaction low.

| Domain | Outcome | Imp | Sat | Opportunity | Measure |
|---|---|---|---|---|---|
| server | minimise time to a ready server | 9 | 4 | high | seconds from import to a connectable URI (p50/p95) |
| server | minimise the chance of corrupting a data directory | 10 | 5 | high | failed starts that leave a corrupt data directory (must be 0) |
| server | know why a start failed and what to do | 8 | 1 | highest | share of injected failures whose error names the cause class (target 100%) |
| server | keep running without a babysitter | 6 | 3 | medium | restarts after a killed postmaster; uptime |
| server | know the disk budget before it fills | 8 | 2 | high | warned margin in GB before exhaustion; false-warning rate |
| data | get correct rows and types back | 10 | 8 | low | type-fidelity checks passing; named errors for unsupported types |
| data | prove a backup restores | 10 | 3 | highest | restores executed per backup taken (target 100%) |
| data | recover to a point in time | 9 | 2 | highest | PITR drills passing; recovery time in seconds |
| data | move data in and out safely | 8 | 6 | medium | round-trip row counts equal; selective restores exact |
| data | find the blocking query | 7 | 1 | high | seconds to name the root blocker |
| extensions | turn on what I need and know it works | 9 | 5 | high | extensions created per requested; smoke calls passed |
| extensions | use vectors, graphs and text | 7 | 4 | medium | recall@k against exact search; cypher round-trips |
| extensions | keep extensions working across upgrades | 8 | 1 | highest | extensions still loading after an upgrade (target 100%) |
| testing | use PostgreSQL in pytest with no setup | 9 | 5 | high | seconds to a first test database; setup failures |
| testing | run tests in parallel safely | 7 | 1 | high | cross-worker collisions at -n 4 (target 0) |
| testing | ship an app carrying its database | 8 | 4 | high | clean-machine install success |

## Non-goals

- A TLS-enabled build (the current wheel is `--without-openssl`; a build project with its own review).
- musllinux wheels (a second toolchain for GEOS/PROJ/AGE).
- Split extension wheels (deferred until size complaints exist).
- A web UI or hosted service: this is a library and CLI.
- Multi-node clustering or replication management beyond a local warm standby.
- An async facade (no user has asked).
- PyPI publication itself: an owner action, reported not done.

## Jobs

| ID | Domain | Actor | Job | Trigger | Done | Status | Affordances | Check | Priority | Target |
|---|---|---|---|---|---|---|---|---|---|---|
| A-SRV-01 | server | developer, CI runner | run a real PostgreSQL with no server install | the app needs a database | a server is running and a URI is returned | works (documented) | `get_server()`, `Server.get_uri()` | C-SRV-01 | P0 | J-SRV-01 |
| A-SRV-02 | server | developer | use one server across a process and clean up safely across processes | two libraries embed PostgreSQL | the last handle stops the server; the data dir is deleted or kept per `cleanup_mode` | works (documented) | `get_server()`, `isolated=`, `cleanup()`, handle counting | C-SRV-02 | P0 | J-SRV-02 |
| A-SRV-03 | server | developer | start a server that is ready before I use it, or fail with a clear error | `get_server()` returns | connections succeed; a broken install raises a named error | works (documented) | readiness poll, `startup_timeout`, exception hierarchy | C-SRV-03 | P0 | J-SRV-03 |
| A-SRV-04 | server | operator | change settings and have them take effect | a setting must change | the server restarts with the new setting and the old value is recoverable | works (documented) | `reconfigure()`, `profile=`, `config=` | C-SRV-04 | P1 | J-SRV-19 |
| A-SRV-05 | server | operator | keep a server alive across failures | the postmaster dies | it is restarted with a logged reason | partial (a loop inside the process; documented) | `supervise()` | C-SRV-05 | P2 | J-SRV-05, J-SRV-23 |
| A-SRV-06 | server | operator | see whether the server is healthy and how full the disk is | before a long job or a backup | a dict with running, ready, pid, port, version, uptime, connections, disk | works (documented) | `health()`, `info()`, `metrics()`, `check_disk()` | C-SRV-06 | P1 | J-SRV-05 |
| A-SRV-07 | server | administrator | create users, set passwords, edit pg_hba | access must be restricted | a role exists and an hba line matches a real connection | works (documented) | `create_user()`, `set_password()`, `add_hba_entry()`, `hba_lines()` | C-SRV-07 | P1 | J-SRV-08, J-SRV-27 |
| A-DAT-01 | data | developer | run SQL and get rows | a query is needed | rows as dicts, or an executed statement | works (documented) | `psql()`, `rows()`, `execute()`, `transaction()`, `connect()` | C-DAT-01 | P0 | J-DAT-01 |
| A-DAT-02 | data | developer | move data in and out | seed, export or restore | the data is in the target database | works (documented) | `dump()`, `restore()`, `dump_sql()`, `load_sql()`, `dumpall()` | C-DAT-02 | P1 | J-DAT-02 |
| A-DAT-03 | data | operator | take a backup I can prove restores | before a risky change | the backup verifies and the restored server answers | works (documented) | `backup()`, `verify_backup()`, `amcheck()` | C-DAT-03 | P0 | J-DAT-03 |
| A-DAT-04 | data | operator | restore to a point in time | a bad change already happened | the server is at the chosen target with a new timeline | partial (POSIX only; Windows untested) | `archive_to()`, `basebackup()`, `restore_to_point()` | C-DAT-04 | P1 | J-DAT-04 |
| A-DAT-05 | data | operator | upgrade a major version with my data | a new wheel ships a new major | the upgraded cluster serves the same data | partial (needs `PG_OLD_BINDIR`) | `upgrade()`, `upgrade_check()` | C-DAT-05 | P2 | J-DAT-30 |
| A-DAT-06 | data | developer | branch a database for parallel experiments | two tests need different states | an independent copy exists | works (documented) | database CRUD, `new_database()` | C-DAT-06 | P2 | J-DAT-22 |
| A-DAT-07 | data | operator | move the data directory | the install or disk changes | the cluster runs from the new path with identical content | missing (no PostgreSQL tool exists; procedure documented only) | none | C-DAT-07 | P2 | J-DAT-31 |
| A-EXT-01 | extensions | developer | know and enable what this build carries | the app needs an extension | `CREATE EXTENSION` succeeds for a listed one | works (documented) | `list_extensions()`, `has_extension()`, `create_extension(s)`, `installed_extensions()` | C-EXT-01 | P0 | J-EXT-01 |
| A-EXT-02 | extensions | developer | store and search vectors | embeddings must persist | nearest neighbours come back in order | works (documented) | `vector.py` helpers, `hybrid_search()` | C-EXT-02 | P1 | J-EXT-02 |
| A-EXT-03 | extensions | developer | model and query a graph | relationships matter | a cypher query returns rows | works (documented) | `create_graph()`, `graph_labels()`, `cypher()` | C-EXT-03 | P2 | J-EXT-14, J-EXT-15 |
| A-EXT-04 | extensions | developer | schedule SQL inside the database | a recurring task exists | a cron job runs and its history is visible | works (documented) | `schedule()`, `unschedule()`, `scheduled_jobs()` (pg_cron) | C-EXT-04 | P2 | J-EXT-16, J-EXT-17 |
| A-EXT-05 | extensions | developer | turn documents and pages into text for search | a corpus must be indexed | chunks and text are stored | works (documented) | `chunk_text()`, `html_to_text()`, `fetch_page()`, `fetch_sitemap()` | C-EXT-05 | P2 | not in this run |
| A-TST-01 | testing | developer | use PostgreSQL in pytest with no setup | a test needs a database | fixtures provide a connection, URI and database | works (documented) | `pg`, `pg_uri`, `pg_database`, `pg_conn`; CLI options | C-TST-01 | P0 | J-TST-01 |
| A-TST-02 | testing | developer | run tests in parallel without collisions | the suite must be fast | each worker gets its own server or database | missing (xdist contract is an open item in HANDOFF.md) | none | C-TST-02 | P1 | J-TST-04 |
| A-TST-03 | testing | developer | ship a Postgres-backed app | the app is distributed | the wheel installs and the app starts on a clean machine | works (documented) | `pip install postgres-embedded`, `python -m postgres_embedded` | C-TST-03 | P0 | J-TST-03 |

Orphan affordances: none found in the documented surface. The CLI's `--follow-log` and `--env` are documented and serve J-SRV-06/J-SRV-01; no control was found that serves no job.

## Features

| Status today | Meaning |
|---|---|
| works | a user can do it end to end, and a check shows it |
| partial | some steps work, or it works for some users only |
| broken | it exists but fails |
| planned | specified in docs or tests, not built |
| implied | nobody wrote it down, but the domain cannot work without it |
| missing | users need it and the product does not have it |

### Run a real PostgreSQL with no server install (J-SRV-01, J-SRV-02, J-SRV-03)

**What it does.** `get_server()` initialises a cluster in a temp dir (or a given `pgdata`), starts it, and returns a handle with a URI. One shared server per process by default; handles are refcounted across processes; `cleanup_mode` decides whether the data dir survives.

**Does not.** Install or manage a system PostgreSQL, run as a service manager (systemd/compose), or provide TLS in this build.

**Status.** Works per README and code. **This run:** improve (measure startup, prove multi-process safety, prove crash recovery).

**Serves.** Outcomes "minimise time to a ready server", "minimise the chance of corrupting a data directory". Evidence: README lifecycle section; HANDOFF tradeoff 8.

**Success.** p95 cold start under a stated budget at a stated machine; two processes sharing one data dir leave exactly one postmaster and a clean stop.

**Acceptance.** A test starts a server, connects, stops it, starts it again on the same dir; a second test runs two processes and counts postmasters; a third kills the postmaster mid-transaction and reconnects after restart.

**Technical.** The lifecycle lives in `postgres_server.py` (2869 lines, `get_server` alone 157 lines). Risk: the readiness timeout and the stale-pid path.

### Query, dump and restore (J-DAT-01, J-DAT-02, J-DAT-03, J-DAT-06)

**What it does.** `rows()` runs `psql` with JSON aggregation; `execute()`/`transaction()` use one cached DBAPI connection; dump/restore helpers wrap the PostgreSQL tools; `backup()` plus `verify_backup()` prove a backup; databases can be created and branched.

**Does not.** Replace a driver for high-throughput OLTP, guarantee JSON for types without a JSON cast (it names the type instead), or encrypt backups at rest by itself.

**Status.** Works per README and code. **This run:** improve (error surfaces, JSON-cast limits, backup restore executed in a test).

**Serves.** Outcomes "get correct rows and types back", "prove a backup restores". Evidence: README Running SQL section; HANDOFF tradeoffs 9-11.

**Success.** A backup is restored into a fresh server by a test; a type without a JSON cast fails with a named error, not a traceback.

**Acceptance.** Executed checks for each helper, including the failure states (empty result, bad SQL, restore to a fresh dir).

**Technical.** `rows()` goes through `json_agg` (AGE's `agtype` has no JSON cast: documented). Backup/PITR live in `postgres_server.py`.

### Point-in-time recovery and upgrades (J-DAT-04, J-DAT-05)

**What it does.** `archive_to()` enables WAL archiving (ALTER SYSTEM + restart), `basebackup()` takes a base backup, `restore_to_point()` replays to a target; `upgrade()` runs `pg_upgrade` against an old bindir.

**Does not.** Run on Windows where the archive commands are POSIX-tested only, choose a retention policy for the operator, or promise zero downtime during a major upgrade.

**Status.** Partial: PITR is POSIX-tested only; the upgrade test skips without `PG_OLD_BINDIR` (HANDOFF).

**This run:** improve (Windows story recorded where users read it; a bundled old version for the upgrade test if feasible).

**Serves.** Outcomes "recover to a point in time", "move data in and out safely". Evidence: HANDOFF open items, README Running for a long time.

**Success.** PITR executed end to end in a check; upgrade executed against a second bundled version or recorded as an unexecuted entry naming the harness.

### Extensions and their features (J-EXT-01..05)

**What it does.** Lists and enables the 57-extension set; vector store and hybrid search over pgvector; AGE graph helpers; pg_cron scheduling; chunking and web fetch for text.

**Does not.** Build new extensions against the wheel automatically, repair a pruned update path, or guarantee every extension works on every platform.

**Status.** Works per README and code. **This run:** improve (per-extension upgrade paths after a wheel upgrade, vector query correctness at scale).

**Serves.** Outcomes "turn on what I need and know it works", "use vectors, graphs and text". Evidence: README Extensions, Vector search documents and graphs; HANDOFF open item on `ALTER EXTENSION ... UPDATE`.

**Success.** Every enabled extension reports its version; upgrading the wheel keeps them usable.

### pytest fixtures (J-TST-01, J-TST-04)

**What it does.** Registers `pg`, `pg_uri`, `pg_database`, `pg_conn` fixtures and CLI options through the `pytest11` entry point.

**Does not.** Provide an xdist-safe server today (J-TST-04 is the target), a Django database router, or an async fixture.

**Status.** Works per README and code; parallel runs (xdist) are an open item.

**This run:** improve (an xdist contract test under `-n 2`, or a recorded unexecuted entry).

**Serves.** Outcomes "use PostgreSQL in pytest with no setup", "run tests in parallel safely". Evidence: HANDOFF open items.

**Success.** `pytest -n 2` with two workers passes without collisions.

## Out of scope for this run

- **MCP agent surface, fixture-graph validation, offline test mode.** Considered as new capabilities and dropped from this run: no user evidence shows the pain (the foundation reviewer named them as cleverness), so they wait for evidence rather than shipping on plausibility.

- **PyPI publication.** An owner action (needs a trusted publisher registered on pypi.org). Recorded in the run report, not done here.
- **musllinux wheels.** A second toolchain for GEOS/PROJ/AGE, a packaging project rather than a capability.
- **A TLS-enabled build.** The current build is `--without-openssl`; enabling it changes the shipped binaries, a build project with its own review.
- **Splitting extension wheels.** Deferred until size complaints exist; no evidence yet.
