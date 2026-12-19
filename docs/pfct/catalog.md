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
| A2 | The extension breadth differentiates | pgserver ships only pgvector, embedded-postgres contrib+pgvector | in this run: compare the extension set with what the target's tests exercise (grep create_extension in tests); later: which extensions users enable (telemetry, absent) | extension work drops in priority |
| A3 | Operators of long-running servers are the same buyer as test-suite developers | no evidence yet | in this run: check whether the backup/upgrade/supervise jobs have tests and docs a test-suite developer would need; if not, treat operators as a separate segment | the operations surface is over-built for the buyer |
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
| server | test my app against database failures | 7 | 1 | high | app error handling exercised at named injection points |
| server | configure access safely | 9 | 3 | high | hba/role matrix passes; no trust rule reachable off-loopback |
| data | move between PostgreSQL versions safely | 8 | 2 | high | upgrade drill passes; post-upgrade suite green |
| data | keep performance from regressing | 8 | 2 | high | p95 per guarded query against a stored baseline |

## Sourcing strategy

Where the benchmark product is also the owner of the method - PostgreSQL for SQL semantics, row security, vacuum, COPY and shutdown; pgvector for vector indexing; pytest for fixtures - the `sota` and the benchmark cite the same document deliberately: it is the primary source for both, and splitting it would mean quoting a secondary summary instead of the specification. Where a separate technique source exists and is stronger (reciprocal rank fusion, the OSDI crash-consistency paper, Prometheus exposition, Hypothesis, SQLancer, pgTAP), that source is cited for the method and the product's own documentation for the benchmark. An automated guard re-points a method only when the new source supports it better than the old one; it rejected four such moves, which is why the shared-document count stays where it is.

## Innovation record

Lenses applied while generating the capability set, and what each produced:

| Lens | Produced |
|---|---|
| Outcome-driven jobs (the catalog's job list) | the base jobs per domain |
| Analogy to adjacent ecosystems | PGlite's in-process idea, Testcontainers' container isolation, pgTAP's in-database assertions |
| Technology push | HNSW/ANN indexing, logical decoding, declarative partitioning, MCP (rejected, see below), Prometheus exposition |
| Non-consumption | the Docker-less CI runner, the unprivileged user, the Windows developer |
| Inversion (what breaks) | start-failure forensics, silent collation corruption, WAL exhaustion, archive gaps, slot-retained WAL |
| Ideal Final Result | pre-warmed cluster template, failures that explain themselves, config rollback |
| Blue Ocean (what no competitor offers) | backup-with-restore, PITR drill, upgrade path, supervision |

Rejected candidates, and why:

- **MCP agent tool surface**: dropped from the target; no user evidence of the pain, and it was named as cleverness by the foundation reviewer. Kept in the catalog as out of scope.
- **Offline test mode and fixture-graph validation**: same reason; dropped.
- **Async facade**: no user has asked (HANDOFF).
- **TLS-enabled build, musllinux, split extension wheels, a web UI**: build or packaging projects with their own reviews; recorded as non-goals.
- **Resource caps (cgroups)**: no archived source for the method; not pursued.
- **Web/search lane for the landscape**: the Ollama lane was absent and the native lane returned noise for general queries; recorded in the landscape note.

### server pool

35 jobs in the target plus the following candidates:

```
- MCP agent tool surface | technology push | rejected | no user evidence of the pain; named as cleverness by review
- resource caps (cgroups/ulimit) | inversion | rejected | no archived method source
- async facade | analogy | rejected | no user has asked (HANDOFF)
- TLS-enabled server build | regulator | rejected | a build project with its own review
- supervise as an OS service | analogy | rejected | systemd/compose own machine-level process
- remote fleet service integration | technology push | rejected | no dependency in this product
- connection cap ergonomics | outcome | reclassified improve | PostgreSQL already has max_connections, superuser and reserved slots
- metrics export | outcome | reclassified improve | Server.metrics() already exists
- backup restore drill | inversion | merged into J-DAT-03 | same outcome as backup verification
- postmaster.opts replay | inversion | kept (J-SRV-21) | distinct from multi-version starts
- PgBouncer | analogy | rejected | a pooler is a separate service, not embedded (named by a reviewer as the real cap benchmark)
- logrotate | analogy | rejected | external rotation is the OS tool; the wrapper prunes its own logs
- pganalyze / pgCenter | analogy | rejected | external monitoring services, not embedded
- systemd / launchd supervision | analogy | rejected | the OS owns detached supervision (documentation unreachable from this host)
- cgroups resource caps | inversion | rejected | no archived method
- web UI | analogy | rejected | non-goal
- multi-node clustering | technology push | rejected | non-goal
- postmaster.opts replay | inversion | kept (J-SRV-21)
- crash-recovery verdict | inversion | kept (J-SRV-24)
- read-only exploration mode | inversion | kept (J-SRV-26)
- log rotation and retention | outcome | kept (J-SRV-25)
- detached supervisor | outcome | kept (J-SRV-23)
- pre-warmed cluster template | ideal final result | kept (J-SRV-37)
- port selection | outcome | kept (J-SRV-30)
- unprivileged start | non-consumption | kept (J-SRV-29)
- Windows wheel | non-consumption | kept (J-SRV-35)
```

### data pool

34 jobs in the target plus the following candidates:

```
- Parquet export | analogy | rejected | needs a dependency and a format spec not in the sources
- logical replication subscriber setup | technology push | rejected | a subscriber is an independent writable cluster with its own lifecycle, unlike a read-only standby of the same lineage
- foreign data wrappers | analogy | rejected | no user evidence
- table-level encryption | regulator | rejected | no archived method
- automatic VACUUM FULL / repack | inversion | rejected | destructive; pg_repack is the benchmark for the bloat action; pgstattuple measures where it is
- pg_dumpall selective restore | outcome | rejected | pg_restore's list file covers it (kept as J-DAT-08)
- query result caching | performance | rejected | premature without a measured hot path
- connection pooler | performance | rejected | PgBouncer is the incumbent and outside the embedded scope
- savepoint helper | correctness | merged (kept as J-DAT-24) | one helper, not two
- test state fingerprint | correctness | merged into J-DAT-19 | same comparison mechanism
- pganalyze | analogy | rejected | external service
- Parquet export | analogy | rejected | needs a dependency and a format spec not in the sources
- foreign data wrappers | analogy | rejected | no user evidence
- table-level encryption | regulator | rejected | no archived method
- connection pooler | performance | rejected | PgBouncer is the incumbent and outside the embedded scope
- query result caching | performance | rejected | premature without a measured hot path
- logical replication subscriber | technology push | rejected | an independent writable cluster with its own lifecycle
- amcheck audit | integrity | reclassified improve | it ships
- checksum verification | integrity | reclassified improve | it ships
- database branching | ergonomics | reclassified improve | new_database ships
- copy_out export | ergonomics | reclassified improve | it ships
- parallel dump | performance | reclassified improve | it ships
- savepoint helper | correctness | merged | one helper (J-DAT-24); the test-facing rollback fixture is a separate improve job, J-TST-05
- test state fingerprint | correctness | merged into J-DAT-19
- driver-correct DSN forms | ergonomics | kept (J-SRV-28)
- CDC consumer | technology push | kept (J-DAT-25)
- warm standby | technology push | kept (J-DAT-26)
```

### extensions pool

23 jobs in the target plus the following candidates:

```
- split extension wheels | packaging | rejected | deferred until size complaints (non-goal)
- extension marketplace / download at runtime | business model | rejected | the wheel is the product
- Madlib / ML extension | technology push | rejected | no user evidence and no archived method
- AGE path algorithms | technology push | rejected | AGE's archived page documents none
- pg_cron job UI | analogy | rejected | the SQL views are the interface
- extension licence inventory | regulator | rejected | compliance metadata is not a user job here
- HNSW parameter auto-tuning | performance | merged into J-EXT-06 | the advisor chooses parameters
- vector store helpers | outcome | kept (existing) | already shipped
- PostGIS raster support | technology push | rejected | no user evidence
- pg_stat_statements reset automation | outcome | merged into J-EXT-19 | the diff job takes snapshots
- extension post-upgrade health | inversion | merged into J-EXT-04 | same upgrade moment
- text/web helpers (chunk, html, fetch) | analogy | kept (existing) | shipped in text.py/web.py
- bloom/pgcrypto/uuid-ossp helpers | technology push | rejected | no job in the target needs them specifically
- h3 GiST index | performance | kept (J-EXT-20) | the index on the cell type
- pgvector iterative scans | performance | rejected | no measured recall problem yet
- trigram threshold tuning | correctness | kept (J-EXT-18)
- cron overlap lock | inversion | kept (J-EXT-17)
- extension footprint report | outcome | kept (J-EXT-05)
- bloom helpers | technology push | rejected | a single index type; the generic extension management already creates it
- citext helpers | technology push | rejected | the case-insensitive search job benchmarks it and uses collations instead
- cube helpers | technology push | rejected | multidimensional boxes with no job that needs them
- earthdistance helpers | technology push | rejected | lat/long distance, which PostGIS serves better and is already in the stack
- fuzzystrmatch helpers | technology push | rejected | string similarity, superseded by pg_trgm for the search job
- hstore helpers | technology push | rejected | key-value columns that jsonb covers natively
- hypopg helpers | technology push | rejected | hypothetical indexes would help the plan-regression job, but no archived method defines the workflow
- intarray helpers | technology push | rejected | integer-array operators no job uses
- ip4r helpers | technology push | rejected | IP range types no job uses
- isn helpers | technology push | rejected | standard-number identifiers no job uses
- lo helpers | technology push | rejected | large objects, while the product moves data by files and dumps
- ltree helpers | technology push | rejected | label trees with no job that needs them
- pageinspect helpers | technology push | rejected | low-level page reading, which amcheck covers for the integrity job
- pg_buffercache helpers | technology push | rejected | buffer contents, useful but no job asks for it
- pg_prewarm helpers | technology push | rejected | preloading, which the cluster template makes less relevant
- pg_qualstats helpers | technology push | rejected | qual statistics, adjacent to pg_stat_statements which is kept
- pg_stat_kcache helpers | technology push | rejected | kernel statistics, outside a portable wheel
- pg_surgery helpers | technology push | rejected | heap repair after corruption, while the amcheck job reports rather than repairs
- pg_visibility helpers | technology push | rejected | visibility map inspection, covered by amcheck's heap checks
- pg_walinspect helpers | technology push | rejected | WAL inspection, adjacent to the recovery-target job which scans the archive
```

### testing pool

28 jobs in the target plus the following candidates:

```
- offline test mode | inversion | rejected | named as cleverness without pain evidence
- fixture-graph validation | inversion | rejected | same
- xdist server isolation | isolation | kept (J-TST-04)
- template clone per test | performance | merged into J-DAT-22 | one clone mechanism
- RLS role matrix | security | merged into J-DAT-13 | the helper owns the matrix
- connection leak detector | inversion | merged into J-TST-35 | the soak counts descriptors
- per-test slow query budget | performance | merged into J-DAT-16 | one log parser
- savepoint rollback fixture | correctness | reclassified improve | Django and SQL savepoints already do it
- Django/SQLAlchemy/Alembic/FastAPI recipes | analogy | reclassified improve | the product documents recipes already
- extension set per test | isolation | reclassified improve | --pg-template-extension exists
- snapshot loading into template | performance | merged into J-DAT-22 | one template path
- wheel smoke test | packaging | kept (J-TST-13)
- CI differential matrix | inversion | kept (J-TST-12)
- duration sharding | performance | kept (J-TST-14)
- mutation score | measurement honesty | kept (J-TST-25)
- SQL fuzzing with oracles | inversion | kept (J-TST-26)
- frozen clock | determinism | kept (J-TST-28)
- performance regression gate | performance | kept (J-TST-29)
- load test record | performance | kept (J-TST-30)
- seeded fake data | non-consumption | kept (J-TST-31)
- deterministic race test | inversion | kept (J-TST-33)
- upgrade-path test | inversion | kept (J-TST-34)
- soak test | inversion | kept (J-TST-35)
- pool isolation | correctness | kept (J-TST-36)
- realistic dump fixture | non-consumption | kept (J-TST-37)
- per-test WAL budget | performance | kept (J-TST-38)
- pgTAP in-database assertions | analogy | kept (J-TST-27)
- property-based SQL tests | technology push | kept (J-TST-24)
- quarantine policy | measurement honesty | kept (J-TST-15)
- snapshot comparison | determinism | kept (J-TST-16)
- pytest-benchmark style timing | analogy | merged into J-TST-29
- unittest.TestCase instead of pytest | analogy | rejected | pytest is the documented interface
```

This record is reconstructed from the run's own history (jobs written, merged, reclassified or rejected during the review rounds), not from a contemporaneous list: the research brief asks for a pool of 40 candidates per domain and this is the closest honest reconstruction. Pool sizes by domain: server 61, data 61, extensions 61, testing 60 (target jobs plus listed candidates). The evidence for each kept capability is its source and its distinctness clause in `target.yaml`.

## Non-goals

- A TLS-enabled build (the current wheel is `--without-openssl`; a build project with its own review).
- musllinux wheels (a second toolchain for GEOS/PROJ/AGE).
- Split extension wheels (deferred until size complaints exist).
- A web UI or hosted service: this is a library and CLI.
- Multi-node clustering or replication management beyond a local warm standby.
- An async facade (no user has asked).
- PyPI publication itself: an owner action, reported not done.

## Jobs

| ID | Domain | Actor | Job | Trigger | Done | Status | Affordances | Check | Priority | Target | Outcome | Measure |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A-SRV-01 | server | developer, CI runner | run a real PostgreSQL with no server install | the app needs a database | a server is running and a URI is returned | works (documented) | `get_server()`, `Server.get_uri()` | C-SRV-01 | P0 | J-SRV-01 | minimise time to a ready server | seconds from import to a connectable URI (p50/p95) |
| A-SRV-02 | server | developer | use one server across a process and clean up safely across processes | two libraries embed PostgreSQL | the last handle stops the server; the data dir is deleted or kept per `cleanup_mode` | works (documented) | `get_server()`, `isolated=`, `cleanup()`, handle counting | C-SRV-02 | P0 | J-SRV-02 | minimise the chance of corrupting a data directory | failed starts that leave a corrupt data directory (must be 0) |
| A-SRV-03 | server | developer | start a server that is ready before I use it, or fail with a clear error | `get_server()` returns | connections succeed; a broken install raises a named error | works (documented) | readiness poll, `startup_timeout`, exception hierarchy | C-SRV-03 | P0 | J-SRV-03 | know why a start failed and what to do | share of injected failures whose error names the cause class (target 100%) |
| A-SRV-04 | server | operator | change settings and have them take effect | a setting must change | the server restarts with the new setting and the old value is recoverable | works (documented) | `reconfigure()`, `profile=`, `config=` | C-SRV-04 | P1 | J-SRV-19 (related: the target adds snapshot and rollback) | keep running without a babysitter | restarts after a killed postmaster; uptime |
| A-SRV-05 | server | operator | keep a server alive across failures | the postmaster dies | it is restarted with a logged reason | partial (a loop inside the process; documented) | `supervise()` | C-SRV-05 | P2 | J-SRV-05, J-SRV-23 | keep running without a babysitter | restarts after a killed postmaster; uptime |
| A-SRV-06 | server | operator | see whether the server is healthy and how full the disk is | before a long job or a backup | a dict with running, ready, pid, port, version, uptime, connections, disk | works (documented) | `health()`, `info()`, `metrics()`, `check_disk()` | C-SRV-06 | P1 | J-SRV-05 | keep running without a babysitter | restarts after a killed postmaster; uptime |
| A-SRV-07 | server | administrator | create users, set passwords, edit pg_hba | access must be restricted | a role exists and an hba line matches a real connection | works (documented) | `create_user()`, `set_password()`, `add_hba_entry()`, `hba_lines()` | C-SRV-07 | P1 | J-SRV-08, J-SRV-27 | configure access safely | hba/role matrix passes; no trust rule reachable off-loopback |
| A-DAT-01 | data | developer | run SQL and get rows | a query is needed | rows as dicts, or an executed statement | works (documented) | `psql()`, `rows()`, `execute()`, `transaction()`, `connect()` | C-DAT-01 | P0 | J-DAT-01 | get correct rows and types back | type-fidelity checks passing; named errors for unsupported types |
| A-DAT-02 | data | developer | move data in and out | seed, export or restore | the data is in the target database | works (documented) | `dump()`, `restore()`, `dump_sql()`, `load_sql()`, `dumpall()` | C-DAT-02 | P1 | J-DAT-02 | move data in and out safely | round-trip row counts equal; selective restores exact |
| A-DAT-03 | data | operator | take a backup I can prove restores | before a risky change | the backup verifies and the restored server answers | works (documented) | `backup()`, `verify_backup()`, `amcheck()` | C-DAT-03 | P0 | J-DAT-03 | prove a backup restores | restores executed per backup taken (target 100%) |
| A-DAT-04 | data | operator | restore to a point in time | a bad change already happened | the server is at the chosen target with a new timeline | partial (POSIX only; Windows untested) | `archive_to()`, `basebackup()`, `restore_to_point()` | C-DAT-04 | P1 | J-DAT-04 (gap: the target covers Windows; this row is the POSIX path) | recover to a point in time | PITR drills passing; recovery time in seconds |
| A-DAT-05 | data | operator | upgrade a major version with my data | a new wheel ships a new major | the upgraded cluster serves the same data | partial (needs `PG_OLD_BINDIR`) | `upgrade()`, `upgrade_check()` | C-DAT-05 | P2 | J-DAT-30 | move between PostgreSQL versions safely | upgrade drill passes; post-upgrade suite green |
| A-DAT-06 | data | developer | branch a database for parallel experiments | two tests need different states | an independent copy exists | works (documented) | database CRUD, `new_database()` | C-DAT-06 | P2 | J-DAT-22 | move data in and out safely | round-trip row counts equal; selective restores exact |
| A-DAT-07 | data | operator | move the data directory | the install or disk changes | the cluster runs from the new path with identical content | missing (no PostgreSQL tool exists; procedure documented only) | none | C-DAT-07 | P2 | J-DAT-31 | minimise the chance of corrupting a data directory | failed starts that leave a corrupt data directory (must be 0) |
| A-EXT-01 | extensions | developer | know and enable what this build carries | the app needs an extension | `CREATE EXTENSION` succeeds for a listed one | works (documented) | `list_extensions()`, `has_extension()`, `create_extension(s)`, `installed_extensions()` | C-EXT-01 | P0 | J-EXT-01 | turn on what I need and know it works | extensions created per requested; smoke calls passed |
| A-EXT-02 | extensions | developer | store and search vectors | embeddings must persist | nearest neighbours come back in order | works (documented) | `vector.py` helpers, `hybrid_search()` | C-EXT-02 | P1 | J-EXT-02 | use vectors, graphs and text | recall@k against exact search; cypher round-trips |
| A-EXT-03 | extensions | developer | model and query a graph | relationships matter | a cypher query returns rows | works (documented) | `create_graph()`, `graph_labels()`, `cypher()` | C-EXT-03 | P2 | J-EXT-14, J-EXT-15 | use vectors, graphs and text | recall@k against exact search; cypher round-trips |
| A-EXT-04 | extensions | developer | schedule SQL inside the database | a recurring task exists | a cron job runs and its history is visible | works (documented) | `schedule()`, `unschedule()`, `scheduled_jobs()` (pg_cron) | C-EXT-04 | P2 | J-EXT-16, J-EXT-17 (related: the target adds overlap reporting) | turn on what I need and know it works | extensions created per requested; smoke calls passed |
| A-EXT-05 | extensions | developer | turn documents and pages into text for search | a corpus must be indexed | chunks and text are stored | works (documented) | `chunk_text()`, `html_to_text()`, `fetch_page()`, `fetch_sitemap()` | C-EXT-05 | P2 | not in this run | none in this run | - |
| A-TST-01 | testing | developer | use PostgreSQL in pytest with no setup | a test needs a database | fixtures provide a connection, URI and database | works (documented) | `pg`, `pg_uri`, `pg_database`, `pg_conn`; CLI options | C-TST-01 | P0 | J-TST-01 | use PostgreSQL in pytest with no setup | seconds to a first test database; setup failures |
| A-TST-02 | testing | developer | run tests in parallel without collisions | the suite must be fast | each worker gets its own server or database | missing (xdist contract is an open item in HANDOFF.md) | none | C-TST-02 | P1 | J-TST-04 | run tests in parallel safely | cross-worker collisions at -n 4 (target 0) |
| A-TST-03 | testing | developer | ship a Postgres-backed app | the app is distributed | the wheel installs and the app starts on a clean machine | works (documented) | `pip install postgres-embedded`, `python -m postgres_embedded` | C-TST-03 | P0 | J-TST-03 | ship an app carrying its database | clean-machine install success |
| J-SRV-04 | server | developer testing an application's failure handling | make the database fail on purpose at a chosen moment and prove the app survives it | the app must be tested against database crashes | the server dies at the chosen point (start, mid-query, checkpoint), the app sees the documented error, and recovery succeeds | planned (new capability) | none yet (planned) | C-SRV-04 | P1 | J-SRV-04 | test my app against database failures | injection points that produce the documented error and recover (target 3 of 3) |
| J-SRV-06 | server | operator | know before the disk fills whether WAL growth will exhaust it | a long transaction or a busy load runs | an advisor reports the checkpoint-based WAL ceiling (max_wal_size), current WAL usage, and a warning with the margin left | planned (new capability) | none yet (planned) | C-SRV-06 | P1 | J-SRV-06 | know the disk budget before it fills | predicted WAL ceiling vs actual peak error (target <= 10%); warning margin in MB |
| J-SRV-07 | server | operator stopping a production-ish local server | stop the server without cutting off work in flight | cleanup or stop is requested while sessions are open | new connections are refused, existing sessions finish (bounded by a timeout), then the server stops | planned (new capability) | none yet (planned) | C-SRV-07 | P2 | J-SRV-07 | keep running without a babysitter | seconds from stop request to server gone; sessions cut before the timeout (target 0) |
| J-SRV-09 | server | operator upgrading a wheel | know whether a locale or collation change will silently invalidate my text indexes | a new version or a platform libc upgrade is installed | a check compares the cluster's provider/locale against the current default and names affected indexes before any upgrade | planned (new capability) | none yet (planned) | C-SRV-09 | P1 | J-SRV-09 | minimise the chance of corrupting a data directory | affected indexes named / affected indexes present (target 100%) |
| J-SRV-10 | server | developer building search over user text | search case- and accent-insensitively without LOWER() indexes everywhere | a text column must match regardless of case | a nondeterministic collation exists in the database and a query using it matches across case | planned (new capability) | none yet (planned) | C-SRV-10 | P3 | J-SRV-10 | get correct rows and types back | case-insensitive matches through the collation (target 100%) |
| J-SRV-12 | server | developer debugging a slow app | find which query is blocking which, and who holds the lock | a query hangs | a report shows the blocked pid, its wait event, the blocking pid, the lock, and the SQL of both | planned (new capability) | none yet (planned) | C-SRV-12 | P1 | J-SRV-12 | find the blocking query | root blocker named correctly in staged lock scenarios (target 100%) |
| J-SRV-14 | data | operator | know my WAL archive is continuous and readable before I need to restore | archiving is enabled | a check walks the archived segments, reports gaps, unreadable segments and timeline switches | planned (new capability) | none yet (planned) | C-SRV-14 | P0 | J-SRV-14 | prove a backup restores | archive gaps reported (target 0 unexplained); timeline switches listed |
| J-SRV-15 | data | operator with a large database | take an incremental backup and know the chain restores | a full base backup exists | an incremental backup is taken, the chain is combined, and a restore of the combined backup answers | planned (new capability) | none yet (planned) | C-SRV-15 | P0 | J-SRV-15 | prove a backup restores | combined restore answers after N incrementals (target 1 chain); restore time in seconds |
| J-SRV-16 | server | developer running several servers on one machine | keep each server's sockets apart and clean up the ones nobody owns | two servers start, or a process dies leaving a socket dir | each server has its own socket directory; orphaned directories from dead servers are identified and removable | planned (new capability) | none yet (planned) | C-SRV-16 | P2 | J-SRV-16 | keep running without a babysitter | orphan socket dirs found after a kill (target 1 of 1); socket collisions (target 0) |
| J-SRV-17 | server | developer needing two PostgreSQL majors at once | run clusters of different versions side by side and move data between them deliberately | a wheel upgrade or a second major is installed | both versions run from their own binaries, and a planned upgrade path is named with its binaries | planned (new capability) | none yet (planned) | C-SRV-17 | P1 | J-SRV-17 | move between PostgreSQL versions safely | versions serving simultaneously (target 2); wrong-binary starts refused (target 100%) |
| J-SRV-18 | server | developer whose server will not start | find out which lock, pid or port is blocking me and what to do | start fails | the report names the blocking resource (stale postmaster.pid, live postmaster, port in use, socket in use) and the exact safe action | planned (new capability) | none yet (planned) | C-SRV-18 | P0 | J-SRV-18 | know why a start failed and what to do | blocked-resource classes named correctly across 4 injected cases (target 100%) |
| J-SRV-20 | server | developer after a crash during first start | recover from a half-initialised data directory instead of a confusing failure | a process dies during initdb | the next start detects the partial init (no PG_VERSION or a lock without server) and either completes or re-inits, saying which | planned (new capability) | none yet (planned) | C-SRV-20 | P1 | J-SRV-20 | minimise the chance of corrupting a data directory | partial-init cases recovered with the action named (target 100%) |
| J-SRV-21 | server | developer returning to a server started earlier | restart a server exactly as it was last started | the process was restarted or the machine rebooted | the start command, options and data dir are read back from the cluster and replayed, or a refusal explains why they are stale | planned (new capability) | none yet (planned) | C-SRV-21 | P1 | J-SRV-21 | minimise time to a ready server | replayed start equal to the previous command line (target 100%) |
| J-SRV-22 | server | operator of a small single-node service | cap how many connections the server accepts and get a clear error past the cap | a load generator opens more connections than the machine can serve | past a configured cap, new connections fail with a named error and the current count, while existing work continues | planned (improve - documented as existing, not yet checked) | none yet (planned) | C-SRV-22 | P2 | J-SRV-22 | keep running without a babysitter | connections refused past the cap with a named error; admin connection still succeeds (target 1) |
| J-SRV-24 | server | operator after an unclean stop or power loss | know the server recovered safely before I trust it again | the process was killed or the machine crashed | the server starts, recovery is reported (whether it ran, the last checkpoint, the outcome), and a query answers | planned (new capability) | none yet (planned) | C-SRV-24 | P1 | J-SRV-24 | minimise the chance of corrupting a data directory | crash cases with recovery reported and the checkpoint named (target 3 of 3) |
| J-SRV-25 | server | operator of a long-running local server | keep the server log from filling the disk, without losing the window I need for diagnosis | the log grows without bound | rotation and retention are configured, old segments are pruned, and the last N days are readable | planned (new capability) | none yet (planned) | C-SRV-25 | P1 | J-SRV-25 | know the disk budget before it fills | days of log retained; segments pruned (measured) |
| J-SRV-26 | server | developer exploring an untrusted database copy | open a database read-only so nothing I type can change it | a dump from somewhere else must be inspected | the session rejects writes with the server's own error, while selects work | planned (new capability) | none yet (planned) | C-SRV-26 | P1 | J-SRV-26 | configure access safely | writes rejected (target 100%); selects succeeding (target 100%) |
| J-SRV-28 | server | developer wiring a driver or ORM | get a connection string that is correct for my driver, not just for psql | the app connects with psycopg, SQLAlchemy or libpq | the DSN/URI for each supported driver form is produced and actually used by that driver in a test | planned (new capability) | none yet (planned) | C-SRV-28 | P1 | J-SRV-28 | minimise time to a ready server | driver forms exercised by the real driver (target 5 of 5) |
| J-DAT-05 | data | developer querying AGE or another typed extension | read results whose column types have no JSON cast | a query returns agtype or a custom type | the value comes back typed (text or binary decoded), or a named UnsupportedTypeError says which type and what to use instead | planned (new capability) | none yet (planned) | C-DAT-05 | P3 | J-DAT-05 | get correct rows and types back | typed fallbacks succeeding / unsupported types encountered; named errors (target 100%) |
| J-DAT-06 | data | developer exporting a large table | stream a huge result without holding it in memory | the result is larger than RAM | rows arrive in bounded chunks and memory stays flat | planned (new capability) | none yet (planned) | C-DAT-06 | P3 | J-DAT-06 | get correct rows and types back | peak RSS while streaming M rows (target flat within 10%) |
| J-DAT-07 | data | developer taking a dump of a big database | dump and restore in parallel | a dump takes minutes | the dump runs with N jobs in directory format and restores with N jobs | planned (improve - documented as existing, not yet checked) | none yet (planned) | C-DAT-07 | P2 | J-DAT-07 | move data in and out safely | wall time at -j N versus -j 1 (speedup measured); restore correctness after parallel restore |
| J-DAT-08 | data | developer restoring into a live database | restore only the objects I choose | a partial recovery is needed | a list file selects objects, and the restore creates exactly them | planned (new capability) | none yet (planned) | C-DAT-08 | P2 | J-DAT-08 | move data in and out safely | objects created equal to the list file (target exact); extra objects (target 0) |
| J-DAT-09 | data | operator after an unclean shutdown | prove the data files are checksum-clean before trusting them | a crash or a hardware suspicion | a checksum verification over the stopped cluster reports ok or the bad blocks | planned (improve - documented as existing, not yet checked) | none yet (planned) | C-DAT-09 | P1 | J-DAT-09 | minimise the chance of corrupting a data directory | checksum verdict ok or bad blocks named; run time on a 100 MB cluster |
| J-DAT-10 | data | operator suspecting index corruption | verify index and heap consistency while the server runs | a query returns wrong rows or a crash happened | amcheck reports ok or names the failing relation and block | planned (improve - documented as existing, not yet checked) | none yet (planned) | C-DAT-10 | P1 | J-DAT-10 | minimise the chance of corrupting a data directory | relations checked and verdict per relation; false negatives (target 0) |
| J-DAT-11 | data | developer using serializable isolation | retry a serialization failure correctly instead of crashing | the server aborts a transaction with a serialization failure | the transaction is retried with backoff up to a bound, and the final outcome is reported | planned (new capability) | none yet (planned) | C-DAT-11 | P3 | J-DAT-11 | get correct rows and types back | retries before success <= bound; non-serialization errors retried (target 0) |
| J-DAT-12 | data | developer coordinating two processes | take a named lock that my database releases for me | two workers must not run a job twice | a named advisory lock is held for the transaction or session and released on exit | planned (new capability) | none yet (planned) | C-DAT-12 | P3 | J-DAT-12 | run tests in parallel safely | locks released at exit (target 100%); leaked locks after a crash (measured) |
| J-DAT-13 | data | developer building multi-user data access | restrict rows by role without hand-writing every WHERE clause | more than one principal reads a table | RLS is enabled with policies for select/insert/update/delete and a test per role proves the filter | planned (new capability) | none yet (planned) | C-DAT-13 | P1 | J-DAT-13 | configure access safely | policy verbs covered (target 4 of 4); rows visible per role matrix (target exact) |
| J-DAT-14 | data | operator | know which tables are bloating and what to do | disk usage grows without data growth | a report lists dead tuples, last autovacuum, wraparound risk and the recommended action per table | planned (new capability) | none yet (planned) | C-DAT-14 | P1 | J-DAT-14 | know the disk budget before it fills | tables ranked with a recommended action; wraparound age margin in millions of XIDs |
| J-DAT-15 | data | developer after a wheel upgrade | catch a query plan regression before it hurts | a new version or a new index | plans for a saved query set are captured before and after, and a changed plan is reported with both plans | planned (new capability) | none yet (planned) | C-DAT-15 | P1 | J-DAT-15 | keep performance from regressing | plan changes reported with both plans; estimate error factor per changed query |
| J-DAT-16 | data | developer tuning a slow app | turn the slow-query log into a ranked list of what to fix | log_min_duration_statement has collected entries | a report ranks statements by total time, groups them by normalized form, and names the worst | planned (new capability) | none yet (planned) | C-DAT-16 | P1 | J-DAT-16 | keep performance from regressing | statements grouped; share of total time in the top 10 (reported) |
| J-DAT-17 | data | operator with logical consumers | manage replication slots so WAL does not grow without bound | a logical consumer exists | a report lists slots with retained WAL, lag and active state, and can drop an abandoned slot after confirming it | planned (new capability) | none yet (planned) | C-DAT-17 | P1 | J-DAT-17 | know the disk budget before it fills | retained WAL bytes per slot; abandoned slots dropped after confirmation (target 1) |
| J-DAT-18 | data | operator with growing time-series data | keep the database small by dropping old data cheaply | data older than a retention window exists | old partitions are dropped in one statement and the space is really freed | planned (new capability) | none yet (planned) | C-DAT-18 | P1 | J-DAT-18 | know the disk budget before it fills | space freed in MB after dropping a partition; dead tuples left (target 0) |
| J-DAT-19 | data | developer migrating between environments | know a migration moved all the data and exactly the data | a dump loaded into a new database | per-table row counts and checksums match the source, and a mismatch names the table | planned (new capability) | none yet (planned) | C-DAT-19 | P2 | J-DAT-19 | move data in and out safely | tables with matching count and checksum (target 100%); mismatches named (target 0) |
| J-DAT-20 | data | developer importing a CSV | load a CSV with the right column types without hand-writing a schema | a CSV must become a table | a CREATE TABLE with inferred types and a COPY that loads it, with a preview before the load | planned (new capability) | none yet (planned) | C-DAT-20 | P2 | J-DAT-20 | move data in and out safely | columns inferred correctly on a sample set (target 100%); load errors (target 0) |
| J-DAT-21 | data | operator with a backup history | keep only the useful backups without breaking the chains that still restore | the archive grows | old backups beyond a policy are removed only when no retained incremental depends on them | planned (new capability) | none yet (planned) | C-DAT-21 | P0 | J-DAT-21 | prove a backup restores | retained chains that still restore (target 100%); bytes deleted |
| J-DAT-23 | data | developer exporting for analysis | export a query to CSV so a spreadsheet or pandas reads it unchanged | analysis moves to another tool | a CSV file with a header, correct quoting, and NULLs distinguishable from empty strings | planned (improve - documented as existing, not yet checked) | none yet (planned) | C-DAT-23 | P2 | J-DAT-23 | move data in and out safely | NULL versus empty string distinguishable (target 100%); round-trip rows equal |
| J-DAT-24 | data | developer using a savepoint-heavy workflow | nest transactions safely | part of a transaction may fail without aborting all of it | a savepoint rolls back the inner part and the outer transaction commits | planned (new capability) | none yet (planned) | C-DAT-24 | P3 | J-DAT-24 | test my app against database failures | inner rollback leaves the outer commit (target 1); rows after rollback equal the savepoint state |
| J-EXT-03 | extensions | developer enabling an extension with prerequisites | enable an extension whose dependencies are missing, and understand the failure | CREATE EXTENSION fails on a dependency | the missing prerequisites are named and CASCADE resolves them, with the resulting set reported | planned (new capability) | none yet (planned) | C-EXT-03 | P1 | J-EXT-03 | turn on what I need and know it works | missing prerequisites named (target 100%); final set after CASCADE reported |
| J-EXT-04 | extensions | operator after a wheel upgrade | upgrade every enabled extension to the new scripts and know which cannot | the wheel changed | each enabled extension is at its target version or named as un-upgradable with the reason | planned (new capability) | none yet (planned) | C-EXT-04 | P1 | J-EXT-04 | turn on what I need and know it works | enabled extensions at target version (target 100%) or named un-upgradable with a reason |
| J-EXT-05 | extensions | operator | know which extension costs me disk | the install is large | a report lists the bytes per extension (library and share files) | planned (new capability) | none yet (planned) | C-EXT-05 | P1 | J-EXT-05 | know the disk budget before it fills | bytes per extension attributed; unattributed bytes (target 0) |
| J-EXT-06 | extensions | developer with a vector table | choose the right vector index for my data size and query pattern | the table grows past exact-search speed | a recommendation (HNSW vs IVFFlat, parameters) with the reasoning and a measured recall/latency comparison | planned (new capability) | none yet (planned) | C-EXT-06 | P2 | J-EXT-06 | use vectors, graphs and text | recall@10 and p95 latency for the recommended index vs exact search; parameters stated |
| J-EXT-07 | extensions | developer waiting on an index build | see an ANN index build progress and know whether it is stuck | CREATE INDEX ... USING hnsw runs long | progress (phase, rows done) is reported or a reason it cannot be is given | planned (new capability) | none yet (planned) | C-EXT-07 | P2 | J-EXT-07 | use vectors, graphs and text | build phase and rows done reported (target: readable at any sample); stuck detection lag |
| J-EXT-08 | extensions | developer who changed the embedding model | migrate a vector column to a new dimension without losing the table | the new model outputs a different size | the column is altered with a plan that states the downtime, or a new column is filled beside the old one | planned (new capability) | none yet (planned) | C-EXT-08 | P2 | J-EXT-08 | use vectors, graphs and text | downtime seconds stated; rows backfilled = 100%; index rebuild time |
| J-EXT-09 | extensions | developer with too many embeddings | cut vector storage without destroying search quality | the vector table dominates disk | a quantization choice (halfvec, bit) is offered with its measured recall loss | planned (new capability) | none yet (planned) | C-EXT-09 | P2 | J-EXT-09 | use vectors, graphs and text | recall loss in percentage points at the chosen quantization (measured before the storage win) |
| J-EXT-10 | extensions | developer tuning hybrid search | know whether my keyword or my vector side is winning, and tune the blend | hybrid results feel wrong | a report shows each side's rank contribution and a blended ranking with a stated fusion rule | planned (new capability) | none yet (planned) | C-EXT-10 | P2 | J-EXT-10 | use vectors, graphs and text | rank contribution per side; fusion rule stated; nDCG on a labelled set |
| J-EXT-11 | extensions | developer storing locations | know which spatial index to build and whether it is being used | geometry queries get slow | a GiST index exists and EXPLAIN shows it used for the query | planned (new capability) | none yet (planned) | C-EXT-11 | P2 | J-EXT-11 | use vectors, graphs and text | GiST index used in the plan for the target query (target yes); seq scans (target 0) |
| J-EXT-12 | extensions | developer importing shapes | find invalid geometries before they break spatial queries | data arrives from a file | invalid rows are listed with the validity reason and can be repaired explicitly | planned (new capability) | none yet (planned) | C-EXT-12 | P2 | J-EXT-12 | use vectors, graphs and text | invalid geometries listed with reasons (target all); repaired explicitly (target all accepted) |
| J-EXT-13 | extensions | developer measuring distances | get distances in the units I mean, not degrees | a distance query returns a strange small number | the query uses geography or a projected CRS and the units are stated | planned (new capability) | none yet (planned) | C-EXT-13 | P2 | J-EXT-13 | use vectors, graphs and text | distance units stated; degree-based distances flagged (target 0) |
| J-EXT-18 | extensions | developer writing a search box | find rows despite typos | a user mistypes a name | fuzzy matches are returned ranked by similarity, with a threshold named | planned (new capability) | none yet (planned) | C-EXT-18 | P2 | J-EXT-18 | use vectors, graphs and text | recall of typo'd queries vs exact, with the threshold named; index used (target yes) |
| J-EXT-19 | extensions | developer tuning queries | compare statement statistics before and after a change | an optimisation is attempted | a snapshot of pg_stat_statements is taken, the change applied, another snapshot taken, and the top movers reported | planned (new capability) | none yet (planned) | C-EXT-19 | P1 | J-EXT-19 | keep performance from regressing | top movers by total time between snapshots; statements matched across restarts |
| J-EXT-20 | extensions | developer bucketing points on a map | group points into hexagonal cells for aggregation and indexing | a map has too many points | points are assigned an h3 cell at a chosen resolution and aggregated per cell | planned (new capability) | none yet (planned) | C-EXT-20 | P2 | J-EXT-20 | use vectors, graphs and text | points per cell at the chosen resolution; h3 index used (target yes) |
| J-EXT-22 | extensions | developer reproducing an environment | recreate exactly this extension set, with versions, somewhere else | a colleague or CI must match my database | a manifest of enabled extensions and versions is exported, and applying it elsewhere reproduces the set or names the impossible ones | planned (new capability) | none yet (planned) | C-EXT-22 | P1 | J-EXT-22 | turn on what I need and know it works | extensions reproduced elsewhere / manifest entries (target 100%); impossible ones named (target all) |
| J-EXT-23 | extensions | operator of the wheel | know which extension upgrade paths this wheel's prune mode removed | a PRUNE_MODE is chosen at build time | a report lists, per extension, the update scripts present and the target versions unreachable because of pruning | planned (new capability) | none yet (planned) | C-EXT-23 | P0 | J-EXT-23 | keep extensions working across upgrades | update targets unreachable due to pruning (listed per extension) |
| J-TST-05 | testing | developer with fast, independent tests | roll every test back so each starts from the same state | each test opens a transaction | the test's writes disappear afterwards while the schema and seeded data remain | planned (improve - documented as existing, not yet checked) | none yet (planned) | C-TST-05 | P1 | J-TST-05 | use PostgreSQL in pytest with no setup | writes surviving a test (target 0); schema and seed intact (target 100%) |
| J-TST-06 | testing | Django developer | point Django's test database at the embedded server | pytest-django or manage.py test runs | DATABASES carries the embedded URI and the suite runs with no external PostgreSQL | planned (improve - documented as existing, not yet checked) | none yet (planned) | C-TST-06 | P1 | J-TST-06 | use PostgreSQL in pytest with no setup | suite pass rate with the embedded server and no external PostgreSQL (target 100%) |
| J-TST-07 | testing | SQLAlchemy developer | get an engine and session bound to the embedded server | an ORM test needs a connection | create_engine(pg_uri) yields a working engine, a session fixture commits and rolls back | planned (improve - documented as existing, not yet checked) | none yet (planned) | C-TST-07 | P1 | J-TST-07 | use PostgreSQL in pytest with no setup | engine/session tests passing; connections surviving teardown (target 0) |
| J-TST-08 | testing | developer with migrations | run my migrations up before a test and down after it, against a real database | a test asserts migrated behaviour | alembic upgrade head runs, the test runs, downgrade returns to base | planned (improve - documented as existing, not yet checked) | none yet (planned) | C-TST-08 | P1 | J-TST-08 | use PostgreSQL in pytest with no setup | migrations up (target head); downgrade back to base (target 1); schema diff after downgrade (target 0) |
| J-TST-09 | testing | FastAPI developer | override the database dependency so an API test uses the embedded server | TestClient runs against the app | app.dependency_overrides uses the embedded session, and the override is cleared afterwards | planned (improve - documented as existing, not yet checked) | none yet (planned) | C-TST-09 | P1 | J-TST-09 | use PostgreSQL in pytest with no setup | overridden dependencies per test; overrides left set after (target 0) |
| J-TST-12 | testing | maintainer of CI | run the same tests with and without a system database service and know which path is exercised | CI has a service-container option | the workflow declares a matrix and each leg states whether it used the embedded server or the service container | planned (new capability) | none yet (planned) | C-TST-12 | P1 | J-TST-12 | use PostgreSQL in pytest with no setup | matrix legs (embedded vs service) and pass rate per leg (target 100%) |
| J-TST-13 | testing | maintainer of the wheel | prove the built wheel works after install, not just the source checkout | cibuildwheel builds a wheel | the wheel installs into a clean environment and a smoke test starts a server | planned (new capability) | none yet (planned) | C-TST-13 | P1 | J-TST-13 | ship an app carrying its database | wheel smoke pass rate per platform (target 100%); source-tree-only runs (target 0) |
| J-TST-14 | testing | developer with long tests | split the suite across workers by measured duration, not by file count | parallel runs finish unevenly | a shard map from recorded durations balances the workers within a stated tolerance | planned (new capability) | none yet (planned) | C-TST-14 | P1 | J-TST-14 | run tests in parallel safely | makespan at -n N vs even split (tolerance stated); worker imbalance |
| J-TST-15 | testing | developer with an intermittently failing test | quarantine a flaky test without hiding a real bug | a test fails and passes on re-run | the test is marked, its history recorded, and its database state reset between attempts | planned (new capability) | none yet (planned) | C-TST-15 | P1 | J-TST-15 | use PostgreSQL in pytest with no setup | quarantined tests with recorded history; expiry date |
| J-TST-16 | testing | developer changing SQL output | catch an unintended change in a query's result shape or values | a query or schema changes | the result is snapshotted and a diff shows exactly what changed, to be accepted or rejected | planned (new capability) | none yet (planned) | C-TST-16 | P1 | J-TST-16 | use PostgreSQL in pytest with no setup | snapshot diffs accepted or rejected (target: every diff reviewed); silent updates (target 0) |
| J-TST-19 | testing | developer testing extension-dependent code | request exactly the extensions a test needs and get a database with them | a test names extensions | a fixture creates them in the test database (or a template) and the test sees them installed | planned (improve - documented as existing, not yet checked) | none yet (planned) | C-TST-19 | P1 | J-TST-19 | use PostgreSQL in pytest with no setup | requested extensions installed (target 100%); leakage to other tests (target 0) |
| J-TST-24 | testing | developer testing SQL that must hold for all inputs | generate edge-case data instead of hand-writing three examples | a query or constraint must be correct for any input | a property test runs generated inputs, and a counterexample is shrunk to a minimal failing row | planned (new capability) | none yet (planned) | C-TST-24 | P1 | J-TST-24 | use PostgreSQL in pytest with no setup | counterexamples shrunk to minimal rows (target 1 per failure); inputs tried |
| J-DAT-25 | data | developer feeding another system from the database | consume database changes as a stream instead of polling | another service must react to rows changing | a logical slot streams inserts/updates/deletes, the consumer acknowledges them, and the slot's retained WAL stays bounded | planned (new capability) | none yet (planned) | C-DAT-25 | P2 | J-DAT-25 | move data in and out safely | changes streamed and acknowledged; retained WAL bounded (target: no growth across idle periods) |
| J-TST-25 | testing | developer trusting a test suite | know whether my tests would catch a bug, not just that they pass | a database helper is well tested by count | mutations of the helper are killed by the tests, and survivors are listed | planned (new capability) | none yet (planned) | C-TST-25 | P1 | J-TST-25 | use PostgreSQL in pytest with no setup | mutation score per helper; surviving mutants listed |
| J-DAT-26 | data | developer needing a read-only copy that keeps up | run a warm standby of my local database for read queries | readers should not compete with writers | a standby from a base backup streams WAL, stays current, and serves read-only queries | planned (new capability) | none yet (planned) | C-DAT-26 | P2 | J-DAT-26 | move data in and out safely | lag in bytes/seconds while serving reads; query answers (target 1) |
| J-TST-26 | testing | developer hardening SQL generation | find wrong results in my query layer by comparing against an oracle | a query builder or migration generates SQL | generated SQL runs against the server, and a disagreement between oracles is reported with the query | planned (new capability) | none yet (planned) | C-TST-26 | P1 | J-TST-26 | use PostgreSQL in pytest with no setup | oracle disagreements found and minimized queries; false positives |
| J-DAT-27 | data | operator configuring archiving | know my archive_command cannot corrupt the archive before I rely on it | archive_to is configured | the command is checked for overwrite refusal and for a nonzero exit on failure, and a test simulates both | planned (new capability) | none yet (planned) | C-DAT-27 | P0 | J-DAT-27 | prove a backup restores | unsafe archive commands refused (target 2 of 2 simulated: overwrite, always-zero) |
| J-TST-27 | testing | developer testing triggers and policies | assert database behaviour from inside the database | a trigger, constraint or RLS policy must be proven | TAP assertions run in SQL and their results are read by the test runner | planned (new capability) | none yet (planned) | C-TST-27 | P1 | J-TST-27 | use PostgreSQL in pytest with no setup | TAP assertions read by the runner (target 100%); unparsed output (target 0) |
| J-DAT-28 | data | operator recovering from a mistake | find the exact recovery target (time or LSN) just before the bad change | someone dropped a table an hour ago | candidate targets are shown from WAL/archive contents with what happened around them, and one can be chosen for restore | planned (new capability) | none yet (planned) | C-DAT-28 | P0 | J-DAT-28 | recover to a point in time | candidate targets around the bad transaction (reported); restore to the chosen one (target 1) |
| J-TST-28 | testing | developer testing time-dependent data | pin the clock so now() and timestamps are reproducible | a test depends on the current time | the Python clock is frozen and the timestamp injected into SQL is fixed, so the same assertions pass tomorrow | planned (new capability) | none yet (planned) | C-TST-28 | P1 | J-TST-28 | use PostgreSQL in pytest with no setup | tests stable across a real date change (target 100%); clock sources pinned (target 2: client and SQL) |
| J-DAT-29 | data | operator whose disk will not shrink | find the transaction that blocks vacuum and space reclamation | dead tuples do not go away | the oldest xmin holder is named with its SQL, age and duration, and the consequence is stated | planned (new capability) | none yet (planned) | C-DAT-29 | P1 | J-DAT-29 | know the disk budget before it fills | xmin holders named (target 100%); blocking age in seconds |
| J-TST-29 | testing | developer guarding performance | fail the build when a query gets slower, not when it is slow | a change touches a hot path | a benchmark runs, statistics are compared with a stored baseline, and a regression beyond the noise fails | planned (new capability) | none yet (planned) | C-TST-29 | P1 | J-TST-29 | keep performance from regressing | p95 per guarded query vs stored baseline; regressions beyond noise (target detected) |
| J-TST-30 | testing | operator preparing for load | stress the server at a realistic concurrent load and keep the result | before a release | pgbench runs a workload at stated clients/duration, and latency and TPS are recorded with the settings | planned (new capability) | none yet (planned) | C-TST-30 | P1 | J-TST-30 | keep performance from regressing | TPS and p95 latency at stated clients/duration, with server settings recorded |
| J-TST-31 | testing | developer needing realistic data | seed a database with plausible, referentially valid data | a demo or a test needs volume | rows are generated per locale and inserted respecting foreign keys, with the seed recorded for reproducibility | planned (new capability) | none yet (planned) | C-TST-31 | P1 | J-TST-31 | use PostgreSQL in pytest with no setup | rows per locale generated; FK violations (target 0); seed reproduces the dataset (target exact) |
| J-TST-33 | testing | developer testing concurrency | reproduce a race between two connections deterministically | a counter or a booking must be safe under concurrency | two sessions interleave at a controlled point, and exactly one of the conflicting outcomes happens | planned (new capability) | none yet (planned) | C-TST-33 | P1 | J-TST-33 | test my app against database failures | interleavings run; conflicting outcomes observed (target exactly 1 per case) |
| J-TST-34 | testing | maintainer of the wheel | prove an upgrade from the previous wheel keeps a user's data and tests green | a new wheel is released | a cluster created by the old version is upgraded, the suite runs against it, and the data matches | planned (new capability) | none yet (planned) | C-TST-34 | P1 | J-TST-34 | use PostgreSQL in pytest with no setup | old-wheel cluster upgraded (target 1); suite pass rate after (target 100%); data comparison (target exact) |
| J-TST-35 | testing | operator running many tests | know the plugin does not leak processes, file descriptors or shared memory over a long run | hundreds of server start/stop cycles | fd counts, process counts and SysV segment counts before and after a soak stay flat | planned (new capability) | none yet (planned) | C-TST-35 | P2 | J-TST-35 | keep running without a babysitter | fd, process and SysV deltas after N cycles (target flat within noise) |
| J-TST-36 | testing | developer with ORM tests | choose pooling that cannot leak state between tests | an engine is shared or created per test | the pool class is right for the test (NullPool or a rolled-back connection), and a test proves no connection survives | planned (new capability) | none yet (planned) | C-TST-36 | P1 | J-TST-36 | run tests in parallel safely | connections surviving a test (target 0); pool class asserted |
| J-TST-37 | testing | developer needing realistic data | load a real dump into the test database before the suite | fixtures must match production shapes | a custom-format archive restores into the test database and the row counts match the archive's | planned (new capability) | none yet (planned) | C-TST-37 | P1 | J-TST-37 | use PostgreSQL in pytest with no setup | restored row counts vs the archive (target 100%); restore time |
| J-TST-38 | testing | developer tuning a busy test | notice a test that generates far more WAL than it should | a test does a bulk write | WAL bytes before and after are compared, and a per-test budget fails the offender | planned (new capability) | none yet (planned) | C-TST-38 | P1 | J-TST-38 | know the disk budget before it fills | WAL bytes per test vs budget; offenders named (target all over budget) |
| J-SRV-29 | server | developer without root on a shared machine | start the server when the default runtime directory is not writable | an unprivileged user on a locked-down host | a private runtime dir is chosen (or XDG_RUNTIME_DIR honoured), the server starts, and the reason for the directory choice is reported | planned (improve - documented as existing, not yet checked) | none yet (planned) | C-SRV-29 | P1 | J-SRV-29 | minimise time to a ready server | unprivileged starts when the default runtime dir is unwritable (target 1); directory reason reported (target 1) |
| J-SRV-30 | server | developer running several servers | choose the port, or let one be chosen, without collisions | two servers need TCP at once | a free port is chosen (or the requested one used), reported in the URI, and a collision is explained | planned (improve - documented as existing, not yet checked) | none yet (planned) | C-SRV-30 | P1 | J-SRV-30 | minimise time to a ready server | port collisions (target 0); URI port equals the chosen port |
| J-SRV-31 | server | developer on a fresh machine | know before initdb whether this machine can run the server | the first get_server on a new host | one report covers permissions, disk space, shared memory, port and executable bit, and names each failing item | planned (new capability) | none yet (planned) | C-SRV-31 | P1 | J-SRV-31 | minimise time to a ready server | preflight items checked (target 5); failing items named (target 100%) |
| J-SRV-32 | server | operator sharing logs and error reports | be sure no password appears in an error message or log line | a connection fails with a password set | a scan of the error and the server log finds no credential-shaped value, including the DSN | implemented by the owner on this branch, check pending | none yet (planned) | C-SRV-32 | P1 | J-SRV-32 | configure access safely | credential-shaped strings in error and log for a hostile password (target 0) |
| J-SRV-33 | server | developer on a newer Python | run on the Python versions my app supports | a new Python (3.13) is the app's interpreter | the suite passes on the newest supported Python, and requires-python states the range honestly | planned (improve - documented as existing, not yet checked) | none yet (planned) | C-SRV-33 | P1 | J-SRV-33 | minimise time to a ready server | suite pass rate on the newest supported Python (target 100%) |
| J-SRV-34 | server | developer on macOS 14 Intel | start the server on my platform, or get a clear unsupported-platform error | initdb fails on start | either the server starts, or the error names the platform triple and the supported ones | planned (improve - documented as existing, not yet checked) | none yet (planned) | C-SRV-34 | P1 | J-SRV-34 | know why a start failed and what to do | platforms classified start or unsupported with the triple named (target 100%) |
| J-SRV-35 | server | developer on Windows | get a working server on Windows, or a clear statement that it is unsupported | pip install on Windows | the wheel starts a server and runs a query, or the error names the platform and what is supported | planned (improve - documented as existing, not yet checked) | none yet (planned) | C-SRV-35 | P1 | J-SRV-35 | know why a start failed and what to do | Windows smoke: server starts and a query answers, or an explicit unsupported statement |
| J-SRV-36 | server | developer creating a database | get UTF-8 for a new database by default instead of the platform encoding | a database is created on Windows | a new database is UTF-8 unless the caller asks otherwise, and the choice is reported | planned (improve - documented as existing, not yet checked) | none yet (planned) | C-SRV-36 | P1 | J-SRV-36 | get correct rows and types back | new databases created UTF-8 by default (target 100%); non-ASCII round-trip passes |
| J-SRV-37 | server | developer starting many servers | start a server in milliseconds by cloning a pre-initialised cluster | repeated starts in a test suite | a cached cluster template is initialised once, cloned per start, and the clone is independent (a write does not leak) | planned (new capability) | none yet (planned) | C-SRV-37 | P1 | J-SRV-37 | minimise time to a ready server | warm start p95 in milliseconds versus a cold initdb start in seconds |
| J-SRV-39 | server | developer relying on text ordering | get a stable default locale so sort order cannot change under me | a cluster is created | the default is a documented stable locale (builtin C.UTF-8), stated in the start report; an inherited LANG is reported as an override the caller chose | planned (improve - documented as existing, not yet checked) | none yet (planned) | C-SRV-39 | P1 | J-SRV-39 | minimise the chance of corrupting a data directory | the locale actually in force is printed and recorded; a libc change is detectable |
| J-SRV-40 | server | developer with a stuck query | end the session that blocks everyone else, after seeing who it is | a lock wait will not clear | the blocker's pid, user, SQL and age are shown, and cancel or terminate runs only after confirmation | planned (new capability) | none yet (planned) | C-SRV-40 | P1 | J-SRV-40 | find the blocking query | blocker resolved by wait graph (target 100%); sessions terminated without confirmation (target 0) |
| J-DAT-32 | data | operator recovering from a mistake | know a point-in-time restore reached exactly the target, no more | a restore to a target time or LSN completed | the restored cluster's last commit is at or before the target and a probe shows the bad change is absent | planned (new capability) | none yet (planned) | C-DAT-32 | P0 | J-DAT-32 | recover to a point in time | restored last commit at or before the target (target 100%); bad-change probe absent (target 1) |
| J-EXT-24 | extensions | operator after a bad extension upgrade | go back to the previous extension version when the new one breaks | an ALTER EXTENSION UPDATE made something fail | the downgrade target is named, its path exists, and the extension works again afterwards | planned (new capability) | none yet (planned) | C-EXT-24 | P1 | J-EXT-24 | keep extensions working across upgrades | downgrade works again afterwards (target 1); downgrade paths found / needed |

Target-only rows (no A- row above) are the jobs this run commits to that the product does not do yet. Priority there is provisional at domain level (data P0 because restore and loss live there; server, extensions and testing P1); the plan sets per-job priority.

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


## Feature entries by domain

One entry per target job, grouped by domain. Generated from `target.yaml`, the jobs table and `measures.yaml`; each non-goal is the nearest sibling's job where a distinctness clause names one, otherwise the domain's.


### server


- **J-SRV-01 run a real PostgreSQL with no server install and no container runtime**
  - What it does: run a real PostgreSQL with no server install and no container runtime
  - Kind: improve (server). Status: exists today (documented, not yet checked). Action class: recommend.
  - Serves: minimise time to a ready server - measure p95 seconds from call to a connectable URI; postmasters after stop = 0.
  - Acceptance: a server is running, ready, and its URI is returned; stopping it leaves no process behind
  - Edge: the 57-extension set, backup/PITR/upgrade/supervision beyond the ancestor, and a measured readiness contract instead of a documented one
  - Does not: Not an OS service manager: systemd, compose or Kubernetes own the machine-level process.
  - Technical: benchmark embedded-postgres (src-embedded-postgres-pypi.md); SOTA n/a; check C-SRV-01.


- **J-SRV-02 share one server across a process and stop it safely across processes**
  - What it does: share one server across a process and stop it safely across processes
  - Kind: improve (server). Status: exists today (documented, not yet checked). Action class: recommend.
  - Serves: minimise the chance of corrupting a data directory - measure postmasters while two processes hold handles = 1; after the last release = 0.
  - Acceptance: exactly one postmaster exists while any handle is alive, and the last handle stops it
  - Edge: an executed two-process test, stale-handle reaping and shared-memory reaping after the count reaches zero
  - Does not: Not an OS service manager: systemd, compose or Kubernetes own the machine-level process.
  - Technical: benchmark pgserver (src-pgserver-pypi.md); SOTA n/a; check C-SRV-02.


- **J-SRV-03 know why the server did not start, from the error, without reading logs**
  - What it does: know why the server did not start, from the error, without reading logs
  - Kind: improve (server). Status: exists today (documented, not yet checked). Action class: report.
  - Serves: know why a start failed and what to do - measure share of injected failure classes whose error names phase, cause and next action (target 100%).
  - Acceptance: the error names the phase (initdb, start, readiness), the cause class (permissions, port, stale pid, missing binaries) and the next action
  - Edge: a structured cause taxonomy over the log and process state, proven by injecting each failure (distinct from J-SRV-18 - this job diagnoses a broken install (permissions, missing binaries); J-SRV-18 identifies a blocking resource (lock, pid, port))
  - Does not: does not do what J-SRV-18 does (find out which lock, pid or port is blocking me and what to do)
  - Technical: benchmark pg_ctl (src-pg-ctl.md); SOTA n/a; check C-SRV-03.


- **J-SRV-04 make the database fail on purpose at a chosen moment and prove the app survives it**
  - What it does: make the database fail on purpose at a chosen moment and prove the app survives it
  - Kind: new (server). Status: missing today. Action class: act.
  - Serves: test my app against database failures - measure injection points that produce the documented error and recover (target 3 of 3).
  - Acceptance: the server dies at the chosen point (start, mid-query, checkpoint), the app sees the documented error, and recovery succeeds
  - Edge: named injection points tied to the lifecycle (not random kills), a steady-state assertion around each, and a recorded recovery verdict (distinct from J-SRV-24 - 04 injects a failure on purpose, J-SRV-24 reconstructs one after the fact)
  - Does not: does not do what J-SRV-24 does (know the server recovered safely before I trust it again)
  - Technical: benchmark Chaos Toolkit (src-tool-chaostoolkit.md); SOTA src-chaos-principles.md; check C-SRV-04.


- **J-SRV-05 watch the server's health with the monitoring stack I already have**
  - What it does: watch the server's health with the monitoring stack I already have
  - Kind: improve (server). Status: exists today (documented, not yet checked). Action class: report.
  - Serves: keep running without a babysitter - measure scrape-parseable metric families exposed (target >= 6).
  - Acceptance: the server exposes counters and gauges (connections, WAL bytes, disk, uptime, checkpoint pressure) at a scrapeable endpoint
  - Edge: an OpenMetrics-compatible exposition with the embedded-server fields as first-class metric names, not a generic exporter bolted on
  - Does not: Not an OS service manager: systemd, compose or Kubernetes own the machine-level process.
  - Technical: benchmark postgres_exporter (src-tool-postgres-exporter.md); SOTA src-prometheus-exposition.md; check C-SRV-05.


- **J-SRV-06 know before the disk fills whether WAL growth will exhaust it**
  - What it does: know before the disk fills whether WAL growth will exhaust it
  - Kind: new (server). Status: missing today. Action class: report.
  - Serves: know the disk budget before it fills - measure predicted WAL ceiling vs actual peak error (target <= 10%); warning margin in MB.
  - Acceptance: an advisor reports the checkpoint-based WAL ceiling (max_wal_size), current WAL usage, and a warning with the margin left
  - Edge: predicts from the server's own settings (checkpoint_timeout, max_wal_size) and measured WAL rate rather than a static disk check (distinct from J-SRV-14 - 06 predicts WAL growth from settings, 14 proves the archive is continuous)
  - Does not: does not do what J-SRV-14 does (know my WAL archive is continuous and readable before I need to restore)
  - Technical: benchmark postgres_exporter (src-tool-postgres-exporter.md); SOTA src-pg-wal-config.md; check C-SRV-06.


- **J-SRV-07 stop the server without cutting off work in flight**
  - What it does: stop the server without cutting off work in flight
  - Kind: new (server). Status: missing today. Action class: recommend.
  - Serves: keep running without a babysitter - measure seconds from stop request to server gone; sessions cut before the timeout (target 0).
  - Acceptance: new connections are refused, existing sessions finish (bounded by a timeout), then the server stops
  - Edge: the smart-to-fast sequence as one call, with the wait observed and the escalated mode reported (distinct from J-SRV-23 - 07 drains connections before a stop, 23 keeps the server running)
  - Does not: does not do what J-SRV-23 does (keep the server supervised even when my Python process exits)
  - Technical: benchmark pg_ctl (src-pg-ctl.md); SOTA src-pg-shutdown.md; check C-SRV-07.


- **J-SRV-08 know my authentication setup is unsafe before someone else connects**
  - What it does: know my authentication setup is unsafe before someone else connects
  - Kind: new (server). Status: missing today. Action class: report.
  - Serves: configure access safely - measure unsafe facts reported per unsafe fixture (target 100%).
  - Acceptance: a report names trust-auth exposure, missing password encryption and weak hba rules, with the exact lines
  - Edge: parses the actual hba file and listener state and cross-checks them (a trust rule only matters if the address is reachable) (distinct from J-SRV-27 - 08 audits authentication exposure, 27 sets up access to begin with)
  - Does not: does not do what J-SRV-27 does (create a role, set its password and let it connect)
  - Technical: benchmark pg_hba.conf and psql (src-pg-hba.md); SOTA src-pg-auth-password.md; check C-SRV-08.


- **J-SRV-09 know whether a locale or collation change will silently invalidate my text indexes**
  - What it does: know whether a locale or collation change will silently invalidate my text indexes
  - Kind: new (server). Status: missing today. Action class: report.
  - Serves: minimise the chance of corrupting a data directory - measure affected indexes named / affected indexes present (target 100%).
  - Acceptance: a check compares the cluster's provider/locale against the current default and names affected indexes before any upgrade
  - Edge: a before-upgrade comparison of the collation actually stored per database against the new default, with EXISTS queries over pg_index using text types (distinct from J-SRV-10 - 09 detects a silent collation hazard, 10 enables a collation feature)
  - Does not: does not do what J-SRV-10 does (search case-insensitively without LOWER() indexes everywhere)
  - Technical: benchmark pg_upgrade (src-pg-upgrade.md); SOTA src-pg-collation.md; check C-SRV-09.


- **J-SRV-10 search case-insensitively without LOWER() indexes everywhere**
  - What it does: search case-insensitively without LOWER() indexes everywhere
  - Kind: new (server). Status: missing today. Action class: act.
  - Serves: get correct rows and types back - measure case-insensitive matches through the collation (target 100%).
  - Acceptance: a nondeterministic collation exists in the database and a query using it matches across case
  - Edge: one call creates the nondeterministic collation and an index, and a test proves the index is used by the query (distinct from J-SRV-09 - 10 enables case-insensitive matching, 09 detects when a collation change breaks indexes)
  - Does not: does not do what J-SRV-09 does (know whether a locale or collation change will silently invalidate my text indexes)
  - Technical: benchmark citext (src-pg-citext.md); SOTA src-pg-collation.md; check C-SRV-10.


- **J-SRV-12 find which query is blocking which, and who holds the lock**
  - What it does: find which query is blocking which, and who holds the lock
  - Kind: new (server). Status: missing today. Action class: report.
  - Serves: find the blocking query - measure root blocker named correctly in staged lock scenarios (target 100%).
  - Acceptance: a report shows the blocked pid, its wait event, the blocking pid, the lock, and the SQL of both
  - Edge: one call that names the root blocker and shows each participant's SQL, which the function alone does not give (distinct from J-SRV-18 - 12 finds the query blocker, 18 a start blocker)
  - Does not: does not do what J-SRV-18 does (find out which lock, pid or port is blocking me and what to do)
  - Technical: benchmark psql (src-pg-monitoring-stats.md); SOTA src-pg-locks-view.md; check C-SRV-12.


- **J-SRV-16 keep each server's sockets apart and clean up the ones nobody owns**
  - What it does: keep each server's sockets apart and clean up the ones nobody owns
  - Kind: new (server). Status: missing today. Action class: act.
  - Serves: keep running without a babysitter - measure orphan socket dirs found after a kill (target 1 of 1); socket collisions (target 0).
  - Acceptance: each server has its own socket directory; orphaned directories from dead servers are identified and removable
  - Edge: a path-length-safe per-server directory plus ownership detection (both this run's design on top of the documented setting) (distinct from J-SRV-18 - 16 allocates an isolated socket dir, 18 diagnoses a collision)
  - Does not: does not do what J-SRV-18 does (find out which lock, pid or port is blocking me and what to do)
  - Technical: benchmark PostgreSQL 18.6 (src-pg-runtime-config.md); SOTA src-pg-runtime-config.md; check C-SRV-16.


- **J-SRV-17 run clusters of different versions side by side and move data between them deliberately**
  - What it does: run clusters of different versions side by side and move data between them deliberately
  - Kind: new (server). Status: missing today. Action class: recommend.
  - Serves: move between PostgreSQL versions safely - measure versions serving simultaneously (target 2); wrong-binary starts refused (target 100%).
  - Acceptance: both versions run from their own binaries, and a planned upgrade path is named with its binaries
  - Edge: per-cluster version detection and a refusal to start a cluster with the wrong binaries (PostgreSQL itself only complains late) (distinct from J-SRV-22 - 17 makes a version move deliberate, 22 bounds connections)
  - Does not: does not do what J-SRV-22 does (cap how many connections the server accepts and get a clear error past the cap)
  - Technical: benchmark pg_upgrade (src-pg-upgrade.md); SOTA src-pg-upgrade.md; check C-SRV-17.


- **J-SRV-18 find out which lock, pid or port is blocking me and what to do**
  - What it does: find out which lock, pid or port is blocking me and what to do
  - Kind: new (server). Status: missing today. Action class: report.
  - Serves: know why a start failed and what to do - measure blocked-resource classes named correctly across 4 injected cases (target 100%).
  - Acceptance: the report names the blocking resource (stale postmaster.pid, live postmaster, port in use, socket in use) and the exact safe action
  - Edge: distinguishes a stale pid from a live one by probing the process, and a port from a socket, with a decision per case (distinct from J-SRV-12 - 18 explains why a start failed, 12 why a query waits)
  - Does not: does not do what J-SRV-12 does (find which query is blocking which, and who holds the lock)
  - Technical: benchmark pg_ctl (src-pg-ctl.md); SOTA src-pg-ctl.md; check C-SRV-18.


- **J-SRV-19 change a setting, prove it took effect, and undo it if it did not**
  - What it does: change a setting, prove it took effect, and undo it if it did not
  - Kind: improve (server). Status: exists today (documented, not yet checked). Action class: recommend.
  - Serves: keep running without a babysitter - measure effective value after apply = requested; rollback restores the snapshot byte-identically.
  - Acceptance: the pre-change config is snapshotted, the setting is applied, the effective value is read back, and a failure restores the snapshot
  - Edge: a stored snapshot and automatic rollback on failure (SHOW read-back is PostgreSQL's own), which ALTER SYSTEM does not give
  - Does not: Not an OS service manager: systemd, compose or Kubernetes own the machine-level process.
  - Technical: benchmark PostgreSQL 18.6 (src-pg-config-setting.md); SOTA src-pg-config-setting.md; check C-SRV-19.


- **J-SRV-20 recover from a half-initialised data directory instead of a confusing failure**
  - What it does: recover from a half-initialised data directory instead of a confusing failure
  - Kind: new (server). Status: missing today. Action class: act.
  - Serves: minimise the chance of corrupting a data directory - measure partial-init cases recovered with the action named (target 100%).
  - Acceptance: the next start detects the partial init (no PG_VERSION or a lock without server) and either completes or re-inits, saying which
  - Edge: a completeness test for a cluster directory before trusting it, with an explicit, logged re-init instead of silent deletion (distinct from J-SRV-24 - 20 recovers a half-initialised directory, 24 reports crash recovery)
  - Does not: does not do what J-SRV-24 does (know the server recovered safely before I trust it again)
  - Technical: benchmark pg_ctl (src-pg-ctl.md); SOTA src-paper-crashconsistency.md; check C-SRV-20.


- **J-SRV-21 restart a server exactly as it was last started**
  - What it does: restart a server exactly as it was last started
  - Kind: new (server). Status: missing today. Action class: act.
  - Serves: minimise time to a ready server - measure replayed start equal to the previous command line (target 100%).
  - Acceptance: the start command, options and data dir are read back from the cluster and replayed, or a refusal explains why they are stale
  - Edge: reads postmaster.opts and validates it against the live cluster before replaying, instead of trusting it blindly (distinct from J-SRV-15 - 21 replays the last start, 15 verifies a backup chain)
  - Does not: does not do what J-SRV-15 does (take an incremental backup and know the chain restores)
  - Technical: benchmark pg_ctl (src-pg-ctl.md); SOTA src-pg-ctl.md; check C-SRV-21.


- **J-SRV-22 cap how many connections the server accepts and get a clear error past the cap**
  - What it does: cap how many connections the server accepts and get a clear error past the cap
  - Kind: improve (server). Status: exists today (documented, not yet checked). Action class: act.
  - Serves: keep running without a babysitter - measure connections refused past the cap with a named error; admin connection still succeeds (target 1).
  - Acceptance: past a configured cap, new connections fail with a named error and the current count, while existing work continues
  - Edge: a named error carrying the current count before the connection is attempted, where the server's own error is generic
  - Does not: Not an OS service manager: systemd, compose or Kubernetes own the machine-level process.
  - Technical: benchmark PostgreSQL 18.6 (max_connections) (src-pg-runtime-config.md); SOTA src-pg-runtime-config.md; check C-SRV-22.


- **J-SRV-23 keep the server supervised even when my Python process exits**
  - What it does: keep the server supervised even when my Python process exits
  - Kind: new (server). Status: missing today. Action class: recommend.
  - Serves: keep running without a babysitter - measure restarts after kills; seconds for the stop command to end the supervisor (target <= 5).
  - Acceptance: a detached supervisor keeps restarting the postmaster, and a stop command ends it cleanly
  - Edge: zero-configuration single node with a stop command and a status file (distinct from J-SRV-07 - 23 keeps the server running detached, 07 drains before a stop)
  - Does not: does not do what J-SRV-07 does (stop the server without cutting off work in flight)
  - Technical: benchmark systemd (src-systemd-service.md); SOTA src-pg-error-handling.md; check C-SRV-23.


- **J-SRV-24 know the server recovered safely before I trust it again**
  - What it does: know the server recovered safely before I trust it again
  - Kind: new (server). Status: missing today. Action class: report.
  - Serves: minimise the chance of corrupting a data directory - measure crash cases with recovery reported and the checkpoint named (target 3 of 3).
  - Acceptance: the server starts, recovery is reported (whether it ran, the last checkpoint, the outcome), and a query answers
  - Edge: a recovery verdict read from the log and the server state, not a raw log dump (distinct from J-SRV-20 - 24 reports recovery after a crash, 20 repairs a partial init)
  - Does not: does not do what J-SRV-20 does (recover from a half-initialised data directory instead of a confusing failure)
  - Technical: benchmark pg_ctl (src-pg-ctl.md); SOTA src-pg-ctl.md; check C-SRV-24.


- **J-SRV-25 keep the server log from filling the disk, without losing the window I need for diagnosis**
  - What it does: keep the server log from filling the disk, without losing the window I need for diagnosis
  - Kind: new (server). Status: missing today. Action class: recommend.
  - Serves: know the disk budget before it fills - measure days of log retained; segments pruned (measured).
  - Acceptance: rotation and retention are configured, old segments are pruned, and the last N days are readable
  - Edge: a retention policy enforced by the wrapper (it rotates and prunes), with the readable window stated (distinct from J-DAT-16 - 25 bounds the log's disk use, 16 ranks what the log says)
  - Does not: does not do what J-DAT-16 does (turn the slow-query log into a ranked list of what to fix)
  - Technical: benchmark PostgreSQL 18.6 (src-pg-logging.md); SOTA src-pg-logging.md; check C-SRV-25.


- **J-SRV-26 open a database read-only so nothing I type can change it**
  - What it does: open a database read-only so nothing I type can change it
  - Kind: new (server). Status: missing today. Action class: act.
  - Serves: configure access safely - measure writes rejected (target 100%); selects succeeding (target 100%).
  - Acceptance: the session rejects writes with the server's own error, while selects work
  - Edge: the mode is enforced at start (default_transaction_read_only) and reported by the server, not a client-side convention (distinct from J-SRV-08 - 26 enforces read-only exploration, 08 audits authentication)
  - Does not: does not do what J-SRV-08 does (know my authentication setup is unsafe before someone else connects)
  - Technical: benchmark PostgreSQL 18.6 (src-pg-config-setting.md); SOTA src-pg-config-setting.md; check C-SRV-26.


- **J-SRV-27 create a role, set its password and let it connect**
  - What it does: create a role, set its password and let it connect
  - Kind: improve (server). Status: exists today (documented, not yet checked). Action class: act.
  - Serves: configure access safely - measure role connections succeeding (target 1); hba lines matched (target 1).
  - Acceptance: the role exists, a password is set, an hba line matches its address, and a real connection as that role succeeds
  - Edge: the wrapper writes the hba line and proves it by connecting as the role
  - Does not: Not an OS service manager: systemd, compose or Kubernetes own the machine-level process.
  - Technical: benchmark PostgreSQL's own tools (createuser, psql ALTER ROLE, hand-edited pg_hba.conf) (src-pg-hba.md); SOTA n/a; check C-SRV-27.


- **J-SRV-28 get a connection string that is correct for my driver, not just for psql**
  - What it does: get a connection string that is correct for my driver, not just for psql
  - Kind: new (server). Status: missing today. Action class: report.
  - Serves: minimise time to a ready server - measure driver forms exercised by the real driver (target 5 of 5).
  - Acceptance: the DSN/URI for each supported driver form is produced and actually used by that driver in a test
  - Edge: every generated form is exercised by the real driver, not only by a string comparison (distinct from J-SRV-16 - 28 builds driver-correct connection strings, 16 isolates the socket those strings reach)
  - Does not: does not do what J-SRV-16 does (keep each server's sockets apart and clean up the ones nobody owns)
  - Technical: benchmark SQLAlchemy (src-sqlalchemy-engine.md); SOTA src-sqlalchemy-engine.md; check C-SRV-28.


- **J-SRV-29 start the server when the default runtime directory is not writable**
  - What it does: start the server when the default runtime directory is not writable
  - Kind: improve (server). Status: exists today (documented, not yet checked). Action class: act.
  - Serves: minimise time to a ready server - measure unprivileged starts when the default runtime dir is unwritable (target 1); directory reason reported (target 1).
  - Acceptance: a private runtime dir is chosen (or XDG_RUNTIME_DIR honoured), the server starts, and the reason for the directory choice is reported
  - Edge: the directory choice is reported, and a read-only default degrades to a temp dir instead of failing (distinct from J-SRV-03 - 03 explains a failure after it happens, 29 prevents the runtime-dir failure)
  - Does not: does not do what J-SRV-03 does (know why the server did not start, from the error, without reading logs)
  - Technical: benchmark pgserver (src-issues-pgserver.md); SOTA src-issues-pgserver.md; check C-SRV-29.


- **J-SRV-30 choose the port, or let one be chosen, without collisions**
  - What it does: choose the port, or let one be chosen, without collisions
  - Kind: improve (server). Status: exists today (documented, not yet checked). Action class: act.
  - Serves: minimise time to a ready server - measure port collisions (target 0); URI port equals the chosen port.
  - Acceptance: a free port is chosen (or the requested one used), reported in the URI, and a collision is explained
  - Edge: the collision explanation names the process holding the port, not just "address in use" (distinct from J-SRV-18 - 30 chooses a free port before start, 18 diagnoses a port already taken)
  - Does not: does not do what J-SRV-18 does (find out which lock, pid or port is blocking me and what to do)
  - Technical: benchmark pgserver (src-issues-pgserver.md); SOTA n/a; check C-SRV-30.


- **J-SRV-31 know before initdb whether this machine can run the server**
  - What it does: know before initdb whether this machine can run the server
  - Kind: new (server). Status: missing today. Action class: report.
  - Serves: minimise time to a ready server - measure preflight items checked (target 5); failing items named (target 100%).
  - Acceptance: one report covers permissions, disk space, shared memory, port and executable bit, and names each failing item
  - Edge: one aggregated report instead of per-error discovery, so a fix cycle is one round (distinct from J-SRV-03 - 31 checks the environment before initdb, 03 explains a failure after it)
  - Does not: does not do what J-SRV-03 does (know why the server did not start, from the error, without reading logs)
  - Technical: benchmark initdb (PostgreSQL 18.6) (src-pg-initdb.md); SOTA src-pg-initdb.md; check C-SRV-31.


- **J-SRV-32 be sure no password appears in an error message or log line**
  - What it does: be sure no password appears in an error message or log line
  - Kind: new (server). Status: missing today. Action class: report.
  - Serves: configure access safely - measure credential-shaped strings in error and log for a hostile password (target 0).
  - Acceptance: a scan of the error and the server log finds no credential-shaped value, including the DSN
  - Edge: a test with a hostile password that asserts its absence everywhere it could surface (distinct from J-SRV-08 - 32 keeps secrets out of output, 08 audits who may connect)
  - Does not: does not do what J-SRV-08 does (know my authentication setup is unsafe before someone else connects)
  - Technical: benchmark psql (src-pg-auth-password.md); SOTA src-pg-logging.md; check C-SRV-32.


- **J-SRV-33 run on the Python versions my app supports**
  - What it does: run on the Python versions my app supports
  - Kind: improve (server). Status: exists today (documented, not yet checked). Action class: report.
  - Serves: minimise time to a ready server - measure suite pass rate on the newest supported Python (target 100%).
  - Acceptance: the suite passes on the newest supported Python, and requires-python states the range honestly
  - Edge: the CI matrix covers the newest Python, and pyproject's range matches what is tested
  - Does not: Not an OS service manager: systemd, compose or Kubernetes own the machine-level process.
  - Technical: benchmark pgserver (src-issues-pgserver.md); SOTA n/a; check C-SRV-33.


- **J-SRV-34 start the server on my platform, or get a clear unsupported-platform error**
  - What it does: start the server on my platform, or get a clear unsupported-platform error
  - Kind: improve (server). Status: exists today (documented, not yet checked). Action class: report.
  - Serves: know why a start failed and what to do - measure platforms classified start or unsupported with the triple named (target 100%).
  - Acceptance: either the server starts, or the error names the platform triple and the supported ones
  - Edge: the platform is checked before initdb, so the error is a platform statement, not a raw command dump
  - Does not: Not an OS service manager: systemd, compose or Kubernetes own the machine-level process.
  - Technical: benchmark pgserver (src-issues-pgserver.md); SOTA n/a; check C-SRV-34.


- **J-SRV-35 get a working server on Windows, or a clear statement that it is unsupported**
  - What it does: get a working server on Windows, or a clear statement that it is unsupported
  - Kind: improve (server). Status: exists today (documented, not yet checked). Action class: report.
  - Serves: know why a start failed and what to do - measure Windows smoke: server starts and a query answers, or an explicit unsupported statement.
  - Acceptance: the wheel starts a server and runs a query, or the error names the platform and what is supported
  - Edge: the platform support is asserted by a smoke test on the wheel, not by a classifier entry
  - Does not: Not an OS service manager: systemd, compose or Kubernetes own the machine-level process.
  - Technical: benchmark pytest-postgresql (src-issues-pytest-postgresql.md); SOTA n/a; check C-SRV-35.


- **J-SRV-36 get UTF-8 for a new database by default instead of the platform encoding**
  - What it does: get UTF-8 for a new database by default instead of the platform encoding
  - Kind: improve (server). Status: exists today (documented, not yet checked). Action class: act.
  - Serves: get correct rows and types back - measure new databases created UTF-8 by default (target 100%); non-ASCII round-trip passes.
  - Acceptance: a new database is UTF-8 unless the caller asks otherwise, and the choice is reported
  - Edge: the encoding is explicit in the create call and tested with non-ASCII data
  - Does not: Not an OS service manager: systemd, compose or Kubernetes own the machine-level process.
  - Technical: benchmark pgserver (src-issues-pgserver.md); SOTA n/a; check C-SRV-36.


- **J-SRV-37 start a server in milliseconds by cloning a pre-initialised cluster**
  - What it does: start a server in milliseconds by cloning a pre-initialised cluster
  - Kind: new (server). Status: missing today. Action class: act.
  - Serves: minimise time to a ready server - measure warm start p95 in milliseconds versus a cold initdb start in seconds.
  - Acceptance: a cached cluster template is initialised once, cloned per start, and the clone is independent (a write does not leak)
  - Edge: the template is checksum-verified before reuse and invalidated when the binaries change (distinct from J-SRV-01 - 37 clones a pre-initialised cluster, 01 starts from scratch) (pytest-postgresql clones a database inside one cluster; this clones an entire pre-initialised cluster)
  - Does not: does not do what J-SRV-01 does (run a real PostgreSQL with no server install and no container runtime)
  - Technical: benchmark pytest-postgresql (src-pytest-postgresql-pypi.md); SOTA src-pg-templatedbs.md; check C-SRV-37.


- **J-SRV-39 get a stable default locale so sort order cannot change under me**
  - What it does: get a stable default locale so sort order cannot change under me
  - Kind: improve (server). Status: exists today (documented, not yet checked). Action class: recommend.
  - Serves: minimise the chance of corrupting a data directory - measure the locale actually in force is printed and recorded; a libc change is detectable.
  - Acceptance: the default is a documented stable locale (builtin C.UTF-8), stated in the start report; an inherited LANG is reported as an override the caller chose
  - Edge: the locale actually in force is printed and recorded with the cluster, so a later glibc change is detectable (distinct from J-SRV-09 - 39 chooses and records the default locale, 09 detects a change that would invalidate indexes)
  - Does not: does not do what J-SRV-09 does (know whether a locale or collation change will silently invalidate my text indexes)
  - Technical: benchmark PostgreSQL 18.6 (src-pg-initdb.md); SOTA src-pg-locale.md; check C-SRV-39.


- **J-SRV-40 end the session that blocks everyone else, after seeing who it is**
  - What it does: end the session that blocks everyone else, after seeing who it is
  - Kind: new (server). Status: missing today. Action class: recommend.
  - Serves: find the blocking query - measure blocker resolved by wait graph (target 100%); sessions terminated without confirmation (target 0).
  - Acceptance: the blocker's pid, user, SQL and age are shown; after confirmation the session ends and the waiting query proceeds or fails
  - Edge: the pid is resolved by the wait graph and the kill is a recommend-then-confirm action, audited (distinct from J-SRV-12 - 12 diagnoses the blocker, 40 ends it after confirmation)
  - Does not: does not do what J-SRV-12 does (find which query is blocking which, and who holds the lock)
  - Technical: benchmark PostgreSQL 18.6 (src-pg-locks-view.md); SOTA src-pg-locks-view.md; check C-SRV-40.


### data


- **J-DAT-01 run SQL and get rows back with the right types**
  - What it does: run SQL and get rows back with the right types
  - Kind: improve (data). Status: exists today (documented, not yet checked). Action class: act.
  - Serves: get correct rows and types back - measure rows returned as dicts (target 100%); tracebacks for unsupported types (target 0).
  - Acceptance: rows come back as dicts; a type without a JSON cast fails with a named error, never a traceback
  - Edge: rows() returns structured dicts via json_agg, with a typed fallback for types JSON cannot carry (distinct from J-DAT-05 - 01 is the ordinary row path, 05 is the typed fallback for unsupported column types)
  - Does not: does not do what J-DAT-05 does (read results whose column types have no JSON cast)
  - Technical: benchmark psycopg 3 (src-psycopg-cursors.md); SOTA n/a; check C-DAT-01.


- **J-DAT-02 dump and restore a database without surprises**
  - What it does: dump and restore a database without surprises
  - Kind: improve (data). Status: exists today (documented, not yet checked). Action class: recommend.
  - Serves: move data in and out safely - measure restored row counts equal to source (target 100% of tables).
  - Acceptance: a dump restores into a fresh database and the row counts match
  - Edge: the wrapper pairs the right format with the right parallelism and verifies the restored row counts (distinct from J-DAT-07 - 02 is the general dump/restore, 07 parallelizes it and 19 verifies it)
  - Does not: does not do what J-DAT-07 does (dump and restore in parallel)
  - Technical: benchmark pg_dump / pg_restore (src-pg-dump.md); SOTA n/a; check C-DAT-02.


- **J-DAT-03 take a backup I can prove restores**
  - What it does: take a backup I can prove restores
  - Kind: improve (data). Status: exists today (documented, not yet checked). Action class: recommend.
  - Serves: prove a backup restores - measure verification pass rate (target 100%); consistency query answers after restore (target 1).
  - Acceptance: the backup verifies and a restored server answers a consistency query
  - Edge: the wrapper runs the restore drill, not only the manifest check
  - Does not: Not a query engine or an ORM: it runs PostgreSQL's own tools.
  - Technical: benchmark pgBackRest (src-tool-pgbackrest.md); SOTA n/a; check C-DAT-03.


- **J-DAT-04 restore to a point in time on Windows**
  - What it does: restore to a point in time on Windows
  - Kind: gap (data). Status: missing today (competitors have it). Action class: recommend.
  - Serves: recover to a point in time - measure Windows coverage: executed or an unexecuted entry naming the harness (target: no silent claim).
  - Acceptance: archive_to and restore_to_point work on Windows, or the limitation is stated where the user reads it
  - Edge: the wrapper's POSIX-only commands are replaced by cross-platform equivalents
  - Does not: Not a query engine or an ORM: it runs PostgreSQL's own tools.
  - Technical: benchmark PostgreSQL 18.6 on Windows (src-pg-pitr.md); SOTA n/a; check C-DAT-04.


- **J-DAT-05 read results whose column types have no JSON cast**
  - What it does: read results whose column types have no JSON cast
  - Kind: new (data). Status: missing today. Action class: report.
  - Serves: get correct rows and types back - measure typed fallbacks succeeding / unsupported types encountered; named errors (target 100%).
  - Acceptance: the value comes back typed (text or binary decoded), or a named UnsupportedTypeError says which type and what to use instead
  - Edge: a typed fallback path chosen from the cursor description, not a global switch (distinct from J-DAT-23 - 05 reads result types, 23 writes an export format)
  - Does not: does not do what J-DAT-23 does (export a query to CSV so a spreadsheet or pandas reads it unchanged)
  - Technical: benchmark psycopg 3 (src-psycopg-cursors.md); SOTA src-pg-copy.md; check C-DAT-05.


- **J-DAT-06 stream a huge result without holding it in memory**
  - What it does: stream a huge result without holding it in memory
  - Kind: new (data). Status: missing today. Action class: act.
  - Serves: get correct rows and types back - measure peak RSS while streaming M rows (target flat within 10%).
  - Acceptance: rows arrive in bounded chunks and memory stays flat
  - Edge: a chunked iterator on the Server API with the cursor closed on error (distinct from J-DAT-05 - 06 streams a large result, 05 types a result)
  - Does not: does not do what J-DAT-05 does (read results whose column types have no JSON cast)
  - Technical: benchmark psycopg 3 (src-psycopg-cursors.md); SOTA src-pg-declare.md; check C-DAT-06.


- **J-DAT-07 dump and restore in parallel**
  - What it does: dump and restore in parallel
  - Kind: improve (data). Status: exists today (documented, not yet checked). Action class: recommend.
  - Serves: move data in and out safely - measure wall time at -j N versus -j 1 (speedup measured); restore correctness after parallel restore.
  - Acceptance: the dump runs with N jobs in directory format and restores with N jobs
  - Edge: format and job flags chosen together (parallel dump requires directory format), refusing impossible combinations (distinct from J-DAT-19 - 07 moves data fast, 19 proves the move was exact)
  - Does not: does not do what J-DAT-19 does (know a migration moved all the data and exactly the data)
  - Technical: benchmark pg_dump / pg_restore (src-pg-dump.md); SOTA src-pg-dump.md; check C-DAT-07.


- **J-DAT-08 restore only the objects I choose**
  - What it does: restore only the objects I choose
  - Kind: new (data). Status: missing today. Action class: recommend.
  - Serves: move data in and out safely - measure objects created equal to the list file (target exact); extra objects (target 0).
  - Acceptance: a list file selects objects, and the restore creates exactly them
  - Edge: a generated list file from table names, with the exact-object assertion (distinct from J-DAT-19 - 08 restores a chosen subset, 19 verifies the whole)
  - Does not: does not do what J-DAT-19 does (know a migration moved all the data and exactly the data)
  - Technical: benchmark pg_restore (src-pg-restore.md); SOTA src-pg-restore.md; check C-DAT-08.


- **J-DAT-09 prove the data files are checksum-clean before trusting them**
  - What it does: prove the data files are checksum-clean before trusting them
  - Kind: improve (data). Status: exists today (documented, not yet checked). Action class: report.
  - Serves: minimise the chance of corrupting a data directory - measure checksum verdict ok or bad blocks named; run time on a 100 MB cluster.
  - Acceptance: a checksum verification over the stopped cluster reports ok or the bad blocks
  - Edge: the check is exposed as a lifecycle step (stop, verify, restart) with the result recorded (distinct from J-DAT-10 - 09 checks page checksums offline, 10 checks index and heap consistency online)
  - Does not: does not do what J-DAT-10 does (verify index and heap consistency while the server runs)
  - Technical: benchmark pg_checksums (src-pg-checksums.md); SOTA src-pg-checksums.md; check C-DAT-09.


- **J-DAT-10 verify index and heap consistency while the server runs**
  - What it does: verify index and heap consistency while the server runs
  - Kind: improve (data). Status: exists today (documented, not yet checked). Action class: report.
  - Serves: minimise the chance of corrupting a data directory - measure relations checked and verdict per relation; false negatives (target 0).
  - Acceptance: amcheck reports ok or names the failing relation and block
  - Edge: a structured verdict per relation, not a boolean, and no rebuild before the verdict
  - Does not: Not a query engine or an ORM: it runs PostgreSQL's own tools.
  - Technical: benchmark amcheck (src-pg-amcheck.md); SOTA src-pg-amcheck.md; check C-DAT-10.


- **J-DAT-11 retry a serialization failure correctly instead of crashing**
  - What it does: retry a serialization failure correctly instead of crashing
  - Kind: new (data). Status: missing today. Action class: recommend.
  - Serves: get correct rows and types back - measure retries before success <= bound; non-serialization errors retried (target 0).
  - Acceptance: the transaction is retried with backoff up to a bound, and the final outcome is reported
  - Edge: retries only the documented serialization SQLSTATE, never general errors, with a bounded attempt count (distinct from J-DAT-24 - 11 retries a serialization failure, 24 rolls back part of one transaction)
  - Does not: does not do what J-DAT-24 does (nest transactions safely)
  - Technical: benchmark psycopg 3 (src-psycopg-transactions.md); SOTA src-pg-transaction-iso.md; check C-DAT-11.


- **J-DAT-12 take a named lock that my database releases for me**
  - What it does: take a named lock that my database releases for me
  - Kind: new (data). Status: missing today. Action class: act.
  - Serves: run tests in parallel safely - measure locks released at exit (target 100%); leaked locks after a crash (measured).
  - Acceptance: a named advisory lock is held for the transaction or session and released on exit
  - Edge: context-manager scoping with the key namespace documented, and the lock level (shared/exclusive, session/transaction) chosen explicitly (distinct from J-DAT-13 - 12 takes a named lock, 13 filters rows by role)
  - Does not: does not do what J-DAT-13 does (restrict rows by role without hand-writing every WHERE clause)
  - Technical: benchmark psql (src-pg-advisory-lock.md); SOTA src-pg-advisory-lock.md; check C-DAT-12.


- **J-DAT-13 restrict rows by role without hand-writing every WHERE clause**
  - What it does: restrict rows by role without hand-writing every WHERE clause
  - Kind: new (data). Status: missing today. Action class: recommend.
  - Serves: configure access safely - measure policy verbs covered (target 4 of 4); rows visible per role matrix (target exact).
  - Acceptance: RLS is enabled with policies for select/insert/update/delete and a test per role proves the filter
  - Edge: a helper that enables RLS and creates a policy per verb, with a matrix test showing each role sees exactly its rows (distinct from J-DAT-12 - 13 filters rows by role, 12 coordinates two processes)
  - Does not: does not do what J-DAT-12 does (take a named lock that my database releases for me)
  - Technical: benchmark PostgreSQL row security (src-pg-rls.md); SOTA src-pg-rls.md; check C-DAT-13.


- **J-SRV-14 know my WAL archive is continuous and readable before I need to restore**
  - What it does: know my WAL archive is continuous and readable before I need to restore
  - Kind: new (data). Status: missing today. Action class: report.
  - Serves: prove a backup restores - measure archive gaps reported (target 0 unexplained); timeline switches listed.
  - Acceptance: a check walks the archived segments, reports gaps, unreadable segments and timeline switches
  - Edge: a continuity check across timelines, which a plain file listing cannot do (distinct from J-SRV-06 - 14 checks archived WAL for gaps, 06 predicts WAL volume)
  - Does not: does not do what J-SRV-06 does (know before the disk fills whether WAL growth will exhaust it)
  - Technical: benchmark pgBackRest (src-tool-pgbackrest.md); SOTA src-pg-pitr.md; check C-SRV-14.


- **J-DAT-14 know which tables are bloating and what to do**
  - What it does: know which tables are bloating and what to do
  - Kind: new (data). Status: missing today. Action class: act.
  - Serves: know the disk budget before it fills - measure tables ranked with a recommended action; wraparound age margin in millions of XIDs.
  - Acceptance: a report lists dead tuples, last autovacuum, wraparound risk and the recommended action per table, and can run the action on request
  - Edge: ranks by cost-recovery, names the action (vacuum, analyze, reindex) and explains it (distinct from J-DAT-29 - 14 ranks bloat, 29 finds the transaction blocking its reclamation), and can run the recommended action on request (pg_repack-style)
  - Does not: does not do what J-DAT-29 does (find the transaction that blocks vacuum and space reclamation)
  - Technical: benchmark pgstattuple (src-pg-pgstattuple.md); SOTA src-pg-vacuum.md; check C-DAT-14.


- **J-SRV-15 take an incremental backup and know the chain restores**
  - What it does: take an incremental backup and know the chain restores
  - Kind: new (data). Status: missing today. Action class: recommend.
  - Serves: prove a backup restores - measure combined restore answers after N incrementals (target 1 chain); restore time in seconds.
  - Acceptance: an incremental backup is taken, the chain is combined, and a restore of the combined backup answers
  - Edge: the chain is tracked and verified as a whole (summaries present, checksum state constant), not just each piece (distinct from J-SRV-21 - 15 verifies a backup chain, 21 replays a start command)
  - Does not: does not do what J-SRV-21 does (restart a server exactly as it was last started)
  - Technical: benchmark pgBackRest (src-tool-pgbackrest.md); SOTA src-pg-basebackup.md; check C-SRV-15.


- **J-DAT-15 catch a query plan regression before it hurts**
  - What it does: catch a query plan regression before it hurts
  - Kind: new (data). Status: missing today. Action class: act.
  - Serves: keep performance from regressing - measure plan changes reported with both plans; estimate error factor per changed query.
  - Acceptance: plans for a saved query set are captured before and after, and a changed plan is reported with both plans
  - Edge: a stored plan fingerprint per query, diffed across versions, with the row-estimate error named (distinct from J-DAT-16 - 15 compares query plans across versions, 16 ranks statements from the log)
  - Does not: does not do what J-DAT-16 does (turn the slow-query log into a ranked list of what to fix)
  - Technical: benchmark pgMustard (src-tool-pgmustard.md); SOTA src-pg-explain.md; check C-DAT-15.


- **J-DAT-16 turn the slow-query log into a ranked list of what to fix**
  - What it does: turn the slow-query log into a ranked list of what to fix
  - Kind: new (data). Status: missing today. Action class: act.
  - Serves: keep performance from regressing - measure statements grouped; share of total time in the top 10 (reported).
  - Acceptance: a report ranks statements by total time, groups them by normalized form, and names the worst
  - Edge: parses the actual log format the server emits, normalizes parameters, and separates count from duration (distinct from J-DAT-15 - 16 ranks log statements, 15 detects a plan regression)
  - Does not: does not do what J-DAT-15 does (catch a query plan regression before it hurts)
  - Technical: benchmark pgBadger (src-tool-pgbadger.md); SOTA src-pg-logging.md; check C-DAT-16.


- **J-DAT-17 manage replication slots so WAL does not grow without bound**
  - What it does: manage replication slots so WAL does not grow without bound
  - Kind: new (data). Status: missing today. Action class: recommend.
  - Serves: know the disk budget before it fills - measure retained WAL bytes per slot; abandoned slots dropped after confirmation (target 1).
  - Acceptance: a report lists slots with retained WAL, lag and active state, and can drop an abandoned slot after confirming it
  - Edge: names the slot responsible for retained WAL before the disk fills, with the safe-drop confirmation (distinct from J-DAT-25 - this job manages slot retention; J-DAT-25 consumes the change stream)
  - Does not: does not do what J-DAT-25 does (consume database changes as a stream instead of polling)
  - Technical: benchmark PostgreSQL 18.6 (src-pg-logical-decoding.md); SOTA src-pg-replication-slots-view.md; check C-DAT-17.


- **J-DAT-18 keep the database small by dropping old data cheaply**
  - What it does: keep the database small by dropping old data cheaply
  - Kind: new (data). Status: missing today. Action class: recommend.
  - Serves: know the disk budget before it fills - measure space freed in MB after dropping a partition; dead tuples left (target 0).
  - Acceptance: old partitions are dropped in one statement and the space is really freed
  - Edge: a retention helper that requires a partitioned table and refuses a plain DELETE path, with space measured after (distinct from J-DAT-21 - 18 drops old table partitions, 21 deletes old backups)
  - Does not: does not do what J-DAT-21 does (keep only the useful backups without breaking the chains that still restore)
  - Technical: benchmark pg_partman (src-tool-pgpartman.md); SOTA src-pg-partitioning.md; check C-DAT-18.


- **J-DAT-19 know a migration moved all the data and exactly the data**
  - What it does: know a migration moved all the data and exactly the data
  - Kind: new (data). Status: missing today. Action class: report.
  - Serves: move data in and out safely - measure tables with matching count and checksum (target 100%); mismatches named (target 0).
  - Acceptance: per-table row counts and checksums match the source, and a mismatch names the table
  - Edge: a full comparison (count plus per-table checksum) that names every differing table, not a spot check (distinct from J-DAT-08 - 19 verifies a whole restore, 8 restores a subset)
  - Does not: does not do what J-DAT-08 does (restore only the objects I choose)
  - Technical: benchmark pg_dump / pg_restore (src-pg-dump.md); SOTA src-pg-dump.md; check C-DAT-19.


- **J-DAT-20 load a CSV with the right column types without hand-writing a schema**
  - What it does: load a CSV with the right column types without hand-writing a schema
  - Kind: new (data). Status: missing today. Action class: act.
  - Serves: move data in and out safely - measure columns inferred correctly on a sample set (target 100%); load errors (target 0).
  - Acceptance: a CREATE TABLE with inferred types and a COPY that loads it, with a preview before the load
  - Edge: inference limited to a closed type set with a preview and a refusal to coerce ambiguous columns silently (distinct from J-DAT-23 - 20 imports a CSV, 23 exports one)
  - Does not: does not do what J-DAT-23 does (export a query to CSV so a spreadsheet or pandas reads it unchanged)
  - Technical: benchmark pgloader (src-tool-pgloader.md); SOTA src-pg-copy.md; check C-DAT-20.


- **J-DAT-21 keep only the useful backups without breaking the chains that still restore**
  - What it does: keep only the useful backups without breaking the chains that still restore
  - Kind: new (data). Status: missing today. Action class: recommend.
  - Serves: prove a backup restores - measure retained chains that still restore (target 100%); bytes deleted.
  - Acceptance: old backups beyond a policy are removed only when no retained incremental depends on them
  - Edge: dependency-aware retention over the chain, refusing to delete an anchor that a kept incremental needs (distinct from J-DAT-27 - 21 deletes backups safely, 27 checks the archive is continuous)
  - Does not: does not do what J-DAT-27 does (know my archive_command cannot corrupt the archive before I rely on it)
  - Technical: benchmark pgBackRest (src-tool-pgbackrest.md); SOTA src-pg-basebackup.md; check C-DAT-21.


- **J-DAT-22 clone a database quickly for an experiment or a test**
  - What it does: clone a database quickly for an experiment or a test
  - Kind: improve (data). Status: exists today (documented, not yet checked). Action class: act.
  - Serves: move data in and out safely - measure writes to the copy visible in the original (target 0); clone time in seconds.
  - Acceptance: an independent copy exists and changes to it do not touch the original
  - Edge: the copy path is chosen by size (template clone when idle, dump/restore otherwise) and the isolation is tested (distinct from J-DAT-26 - 22 is a disposable clone, 26 is a continuously updated standby)
  - Does not: does not do what J-DAT-26 does (run a warm standby of my local database for read queries)
  - Technical: benchmark PostgreSQL 18.6 (src-pg-templatedbs.md); SOTA src-pg-templatedbs.md; check C-DAT-22.


- **J-DAT-23 export a query to CSV so a spreadsheet or pandas reads it unchanged**
  - What it does: export a query to CSV so a spreadsheet or pandas reads it unchanged
  - Kind: improve (data). Status: exists today (documented, not yet checked). Action class: act.
  - Serves: move data in and out safely - measure NULL versus empty string distinguishable (target 100%); round-trip rows equal.
  - Acceptance: a CSV file with a header, correct quoting, and NULLs distinguishable from empty strings
  - Edge: NULL versus empty-string kept distinct in the output, which a naive CSV export loses
  - Does not: Not a query engine or an ORM: it runs PostgreSQL's own tools.
  - Technical: benchmark psql (src-pg-copy.md); SOTA src-pg-copy.md; check C-DAT-23.


- **J-DAT-24 nest transactions safely**
  - What it does: nest transactions safely
  - Kind: new (data). Status: missing today. Action class: act.
  - Serves: test my app against database failures - measure inner rollback leaves the outer commit (target 1); rows after rollback equal the savepoint state.
  - Acceptance: a savepoint rolls back the inner part and the outer transaction commits
  - Edge: a context manager that emits SAVEPOINT / ROLLBACK TO / RELEASE and keeps the outer transaction alive (distinct from J-DAT-11 - 24 nests inside a transaction, 11 retries a whole one)
  - Does not: does not do what J-DAT-11 does (retry a serialization failure correctly instead of crashing)
  - Technical: benchmark psycopg 3 (src-psycopg-transactions.md); SOTA src-pg-savepoint.md; check C-DAT-24.


- **J-DAT-25 consume database changes as a stream instead of polling**
  - What it does: consume database changes as a stream instead of polling
  - Kind: new (data). Status: missing today. Action class: recommend.
  - Serves: move data in and out safely - measure changes streamed and acknowledged; retained WAL bounded (target: no growth across idle periods).
  - Acceptance: a logical slot streams inserts/updates/deletes, the consumer acknowledges them, and the slot's retained WAL stays bounded
  - Edge: acknowledgement and retained-WAL accounting are visible, so an abandoned consumer cannot fill the disk silently (distinct from J-DAT-17 - 25 consumes changes, 17 accounts for their retention)
  - Does not: does not do what J-DAT-17 does (manage replication slots so WAL does not grow without bound)
  - Technical: benchmark Debezium (src-tool-debezium.md); SOTA src-pg-logical-decoding.md; check C-DAT-25.


- **J-DAT-26 run a warm standby of my local database for read queries**
  - What it does: run a warm standby of my local database for read queries
  - Kind: new (data). Status: missing today. Action class: act.
  - Serves: move data in and out safely - measure lag in bytes/seconds while serving reads; query answers (target 1).
  - Acceptance: a standby from a base backup streams WAL, stays current, and serves read-only queries
  - Edge: the standby is managed through the same lifecycle (start, stop, catch-up reported) (distinct from J-DAT-22 - 26 keeps a standby current, 22 clones once)
  - Does not: does not do what J-DAT-22 does (clone a database quickly for an experiment or a test)
  - Technical: benchmark PostgreSQL 18.6 (src-pg-pitr.md); SOTA src-pg-pitr.md; check C-DAT-26.


- **J-DAT-27 know my archive_command cannot corrupt the archive before I rely on it**
  - What it does: know my archive_command cannot corrupt the archive before I rely on it
  - Kind: new (data). Status: missing today. Action class: report.
  - Serves: prove a backup restores - measure unsafe archive commands refused (target 2 of 2 simulated: overwrite, always-zero).
  - Acceptance: the command is checked for overwrite refusal and for a nonzero exit on failure, and a test simulates both
  - Edge: a behavioural test (it runs the command against an existing file and a failing copy) rather than a string check (distinct from J-DAT-28 - 27 checks the archive, 28 finds a recovery target in it)
  - Does not: does not do what J-DAT-28 does (find the exact recovery target (time or LSN) just before the bad change)
  - Technical: benchmark pgBackRest (src-tool-pgbackrest.md); SOTA src-pg-pitr.md; check C-DAT-27.


- **J-DAT-28 find the exact recovery target (time or LSN) just before the bad change**
  - What it does: find the exact recovery target (time or LSN) just before the bad change
  - Kind: new (data). Status: missing today. Action class: report.
  - Serves: recover to a point in time - measure candidate targets around the bad transaction (reported); restore to the chosen one (target 1).
  - Acceptance: candidate targets are shown from WAL/archive contents with what happened around them, and one can be chosen for restore
  - Edge: the target is derived from what the WAL actually contains, not from the operator's memory (distinct from J-DAT-27 - 28 finds a target, 27 proves the archive is whole)
  - Does not: does not do what J-DAT-27 does (know my archive_command cannot corrupt the archive before I rely on it)
  - Technical: benchmark pgBackRest (src-tool-pgbackrest.md); SOTA src-pg-pitr.md; check C-DAT-28.


- **J-DAT-29 find the transaction that blocks vacuum and space reclamation**
  - What it does: find the transaction that blocks vacuum and space reclamation
  - Kind: new (data). Status: missing today. Action class: report.
  - Serves: know the disk budget before it fills - measure xmin holders named (target 100%); blocking age in seconds.
  - Acceptance: the oldest xmin holder is named with its SQL, age and duration, and the consequence is stated
  - Edge: names the specific backend holding the xmin horizon instead of only reporting bloat (distinct from J-DAT-14 - 29 names who blocks vacuum, 14 reports what is bloated)
  - Does not: does not do what J-DAT-14 does (know which tables are bloating and what to do)
  - Technical: benchmark pg_stat_activity (PostgreSQL 18.6) (src-pg-monitoring-stats.md); SOTA src-pg-monitoring-stats.md; check C-DAT-29.


- **J-DAT-30 upgrade a major version with my data**
  - What it does: upgrade a major version with my data
  - Kind: improve (data). Status: exists today (documented, not yet checked). Action class: recommend.
  - Serves: move between PostgreSQL versions safely - measure post-upgrade row counts equal to pre-upgrade (target 100%); or an unexecuted entry naming PG_OLD_BINDIR.
  - Acceptance: the upgraded cluster serves the same data (or the run records the unexecuted entry naming PG_OLD_BINDIR)
  - Edge: the wrapper locates both trees, checks the preconditions (checksums, sockets) and verifies the data after (distinct from J-TST-34 - 30 is the upgrade operation itself, 34 tests it from the previous wheel and 17 runs versions side by side)
  - Does not: does not do what J-TST-34 does (prove an upgrade from the previous wheel keeps a user's data and tests green)
  - Technical: benchmark pg_upgrade (src-pg-upgrade.md); SOTA n/a; check C-DAT-30.


- **J-DAT-31 move the data directory to a new path or disk**
  - What it does: move the data directory to a new path or disk
  - Kind: improve (data). Status: exists today (documented, not yet checked). Action class: recommend.
  - Serves: minimise the chance of corrupting a data directory - measure content hash before = after (target 100%); paths it cannot rewrite named (target 0 silent).
  - Acceptance: the cluster runs from the new path with identical content, or a refusal names the stored path it cannot rewrite
  - Edge: a pre-move inventory of stored absolute paths and a checked move with a content comparison
  - Does not: Not a query engine or an ORM: it runs PostgreSQL's own tools.
  - Technical: benchmark PostgreSQL 18.6 (src-pg-ctl.md); SOTA n/a; check C-DAT-31.


- **J-DAT-32 know a point-in-time restore reached exactly the target, no more**
  - What it does: know a point-in-time restore reached exactly the target, no more
  - Kind: new (data). Status: missing today. Action class: report.
  - Serves: recover to a point in time - measure restored last commit at or before the target (target 100%); bad-change probe absent (target 1).
  - Acceptance: the restored cluster's last commit is at or before the target and a probe shows the bad change is absent
  - Edge: a before/after probe of the bad change, not only a timeline number (distinct from J-DAT-28 - 28 finds the target, 32 proves the restore reached exactly it)
  - Does not: does not do what J-DAT-28 does (find the exact recovery target (time or LSN) just before the bad change)
  - Technical: benchmark pgBackRest (src-tool-pgbackrest.md); SOTA src-pg-pitr.md; check C-DAT-32.


### extensions


- **J-EXT-01 know which extensions this build carries and turn one on**
  - What it does: know which extensions this build carries and turn one on
  - Kind: improve (extensions). Status: exists today (documented, not yet checked). Action class: act.
  - Serves: turn on what I need and know it works - measure extensions listed (target 57); create+verify success rate (target 100% of enabled).
  - Acceptance: the extension is listed, created, and reported installed with its version
  - Edge: a full inventory of 57 extensions with versions and a create/verify pair, not one bundled extension
  - Does not: Not a package manager for arbitrary extensions: it manages the set the wheel carries.
  - Technical: benchmark embedded-postgres (src-embedded-postgres-pypi.md); SOTA n/a; check C-EXT-01.


- **J-EXT-02 store embeddings and search them well**
  - What it does: store embeddings and search them well
  - Kind: improve (extensions). Status: exists today (documented, not yet checked). Action class: act.
  - Serves: use vectors, graphs and text - measure recall@10 vs exact search; ANN index used in the plan (target yes).
  - Acceptance: nearest neighbours come back in order and an ANN index is used
  - Edge: helpers that choose the index type, monitor the build and tune hybrid weights (distinct from J-EXT-06 - 02 is the vector store at all, 06 chooses its index and 07 watches the build)
  - Does not: does not do what J-EXT-06 does (choose the right vector index for my data size and query pattern)
  - Technical: benchmark pgvectorscale (src-tool-pgvectorscale.md); SOTA n/a; check C-EXT-02.


- **J-EXT-03 enable an extension whose dependencies are missing, and understand the failure**
  - What it does: enable an extension whose dependencies are missing, and understand the failure
  - Kind: new (extensions). Status: missing today. Action class: act.
  - Serves: turn on what I need and know it works - measure missing prerequisites named (target 100%); final set after CASCADE reported.
  - Acceptance: the missing prerequisites are named and CASCADE resolves them, with the resulting set reported
  - Edge: a pre-flight dependency report before the attempt, and the final set listed after (distinct from J-EXT-22 - 03 resolves dependencies at creation, 22 reproduces an exact set elsewhere)
  - Does not: does not do what J-EXT-22 does (recreate exactly this extension set, with versions, somewhere else)
  - Technical: benchmark CREATE EXTENSION (src-pg-createextension.md); SOTA src-pg-createextension.md; check C-EXT-03.


- **J-EXT-04 upgrade every enabled extension to the new scripts and know which cannot**
  - What it does: upgrade every enabled extension to the new scripts and know which cannot
  - Kind: new (extensions). Status: missing today. Action class: recommend.
  - Serves: turn on what I need and know it works - measure enabled extensions at target version (target 100%) or named un-upgradable with a reason.
  - Acceptance: each enabled extension is at its target version or named as un-upgradable with the reason
  - Edge: a matrix of enabled vs available versions across every database, not just the default one (distinct from J-EXT-23 - 04 upgrades enabled extensions, 23 audits which update paths pruning removed)
  - Does not: does not do what J-EXT-23 does (know which extension upgrade paths this wheel's prune mode removed)
  - Technical: benchmark ALTER EXTENSION UPDATE (src-pg-alterextension.md); SOTA src-pg-alterextension.md; check C-EXT-04.


- **J-EXT-05 know which extension costs me disk**
  - What it does: know which extension costs me disk
  - Kind: new (extensions). Status: missing today. Action class: report.
  - Serves: know the disk budget before it fills - measure bytes per extension attributed; unattributed bytes (target 0).
  - Acceptance: a report lists the bytes per extension (library and share files)
  - Edge: attribution per extension from its control file's files, not a directory guess (distinct from J-EXT-09 - 05 reports disk per extension, 09 reduces vector storage)
  - Does not: does not do what J-EXT-09 does (cut vector storage without destroying search quality)
  - Technical: benchmark PostgreSQL 18.6 (src-pg-createextension.md); SOTA src-pg-createextension.md; check C-EXT-05.


- **J-EXT-06 choose the right vector index for my data size and query pattern**
  - What it does: choose the right vector index for my data size and query pattern
  - Kind: new (extensions). Status: missing today. Action class: act.
  - Serves: use vectors, graphs and text - measure recall@10 and p95 latency for the recommended index vs exact search; parameters stated.
  - Acceptance: a recommendation (HNSW vs IVFFlat, parameters) with the reasoning and a measured recall/latency comparison
  - Edge: measures recall against exact search on the user's own data before recommending, and compares HNSW with IVFFlat for the user's data size (distinct from J-EXT-07 - 06 chooses an ANN index, 07 watches its build)
  - Does not: does not do what J-EXT-07 does (see an ANN index build progress and know whether it is stuck)
  - Technical: benchmark pgvectorscale (src-tool-pgvectorscale.md); SOTA src-paper-hnsw.md; check C-EXT-06.


- **J-EXT-07 see an ANN index build progress and know whether it is stuck**
  - What it does: see an ANN index build progress and know whether it is stuck
  - Kind: new (extensions). Status: missing today. Action class: report.
  - Serves: use vectors, graphs and text - measure build phase and rows done reported (target: readable at any sample); stuck detection lag.
  - Acceptance: progress (phase, rows done) is reported or a reason it cannot be is given
  - Edge: separates "building" from "waiting on a lock" from "idle" using server state (distinct from J-EXT-06 - 07 monitors the build, 06 chooses the index)
  - Does not: does not do what J-EXT-06 does (choose the right vector index for my data size and query pattern)
  - Technical: benchmark pgvector (src-vec-pgvector.md); SOTA src-pg-progress-reporting.md; check C-EXT-07.


- **J-EXT-08 migrate a vector column to a new dimension without losing the table**
  - What it does: migrate a vector column to a new dimension without losing the table
  - Kind: new (extensions). Status: missing today. Action class: act.
  - Serves: use vectors, graphs and text - measure downtime seconds stated; rows backfilled = 100%; index rebuild time.
  - Acceptance: the column is altered with a plan that states the downtime, or a new column is filled beside the old one
  - Edge: a staged plan (new column, backfill, index, swap) with the index rebuild cost measured (distinct from J-EXT-09 - 08 changes vector dimension, 09 changes vector precision)
  - Does not: does not do what J-EXT-09 does (cut vector storage without destroying search quality)
  - Technical: benchmark pgvector (src-vec-pgvector.md); SOTA src-vec-pgvector.md; check C-EXT-08.


- **J-EXT-09 cut vector storage without destroying search quality**
  - What it does: cut vector storage without destroying search quality
  - Kind: new (extensions). Status: missing today. Action class: act.
  - Serves: use vectors, graphs and text - measure recall loss in percentage points at the chosen quantization (measured before the storage win).
  - Acceptance: a quantization choice (halfvec, bit) is offered with its measured recall loss
  - Edge: the recall loss is measured on the user's data before the storage win is taken (distinct from J-EXT-08 - 09 changes precision, 08 changes dimension)
  - Does not: does not do what J-EXT-08 does (migrate a vector column to a new dimension without losing the table)
  - Technical: benchmark pgvector (src-vec-pgvector.md); SOTA src-vec-pgvector.md; check C-EXT-09.


- **J-EXT-10 know whether my keyword or my vector side is winning, and tune the blend**
  - What it does: know whether my keyword or my vector side is winning, and tune the blend
  - Kind: new (extensions). Status: missing today. Action class: report.
  - Serves: use vectors, graphs and text - measure rank contribution per side; fusion rule stated; nDCG on a labelled set.
  - Acceptance: a report shows each side's rank contribution and a blended ranking with a stated fusion rule
  - Edge: the fusion rule is explicit (RRF vs weighted) and the weights are derived from measured contribution (distinct from J-EXT-19 - 10 tunes hybrid ranking weights, 19 diffs statement statistics)
  - Does not: does not do what J-EXT-19 does (compare statement statistics before and after a change)
  - Technical: benchmark pg_trgm (src-pg-trgm.md); SOTA src-paper-rrf.md; check C-EXT-10.


- **J-EXT-11 know which spatial index to build and whether it is being used**
  - What it does: know which spatial index to build and whether it is being used
  - Kind: new (extensions). Status: missing today. Action class: act.
  - Serves: use vectors, graphs and text - measure GiST index used in the plan for the target query (target yes); seq scans (target 0).
  - Acceptance: a GiST index exists and EXPLAIN shows it used for the query
  - Edge: checks index usage in the actual plan, not only its existence (distinct from J-EXT-13 - 11 picks the spatial index, 13 gets the units right)
  - Does not: does not do what J-EXT-13 does (get distances in the units I mean, not degrees)
  - Technical: benchmark PostGIS (src-geo-dbmanagement.md); SOTA src-geo-postgis.md; check C-EXT-11.


- **J-EXT-12 find invalid geometries before they break spatial queries**
  - What it does: find invalid geometries before they break spatial queries
  - Kind: new (extensions). Status: missing today. Action class: report.
  - Serves: use vectors, graphs and text - measure invalid geometries listed with reasons (target all); repaired explicitly (target all accepted).
  - Acceptance: invalid rows are listed with the validity reason and can be repaired explicitly
  - Edge: a full-table audit with per-row reasons and an explicit repair list, not an auto-fix (distinct from J-EXT-13 - 12 audits geometry validity, 13 measures distances)
  - Does not: does not do what J-EXT-13 does (get distances in the units I mean, not degrees)
  - Technical: benchmark PostGIS (src-geo-stisvalid.md); SOTA src-geo-stisvalid.md; check C-EXT-12.


- **J-EXT-13 get distances in the units I mean, not degrees**
  - What it does: get distances in the units I mean, not degrees
  - Kind: new (extensions). Status: missing today. Action class: act.
  - Serves: use vectors, graphs and text - measure distance units stated; degree-based distances flagged (target 0).
  - Acceptance: the query uses geography or a projected CRS and the units are stated
  - Edge: a check that flags degree-based distance on a geographic CRS and suggests the right operator (distinct from J-EXT-12 - 13 measures in the right units, 12 repairs invalid shapes)
  - Does not: does not do what J-EXT-12 does (find invalid geometries before they break spatial queries)
  - Technical: benchmark PostGIS (src-geo-dbmanagement.md); SOTA src-geo-dbmanagement.md; check C-EXT-13.


- **J-EXT-14 discover the labels and properties my graph actually has**
  - What it does: discover the labels and properties my graph actually has
  - Kind: new (extensions). Status: missing today. Action class: report.
  - Serves: use vectors, graphs and text - measure labels, edge labels and property keys with counts (target: all discovered).
  - Acceptance: labels, edge labels and property keys are listed with counts
  - Edge: a discovery call over the graph's own catalogue rather than a written-down schema (distinct from J-EXT-15 - 14 discovers the graph schema, 15 passes values into cypher safely)
  - Does not: does not do what J-EXT-15 does (pass user values into cypher without injection)
  - Technical: benchmark Apache AGE (src-age-docs.md); SOTA src-age-docs.md; check C-EXT-14.


- **J-EXT-15 pass user values into cypher without injection**
  - What it does: pass user values into cypher without injection
  - Kind: new (extensions). Status: missing today. Action class: recommend.
  - Serves: use vectors, graphs and text - measure injection attempt treated as data (target 100%); executed fragments (target 0).
  - Acceptance: the value is a bound parameter, and a test with a quote and a comment proves it is data
  - Edge: a parameterized cypher helper with an injection regression test, which the AGE examples do not show (distinct from J-EXT-14 - 15 parameterizes cypher, 14 discovers its labels)
  - Does not: does not do what J-EXT-14 does (discover the labels and properties my graph actually has)
  - Technical: benchmark Apache AGE (src-age-docs.md); SOTA src-age-docs.md; check C-EXT-15.


- **J-EXT-16 see whether my cron jobs ran, failed or overlapped**
  - What it does: see whether my cron jobs ran, failed or overlapped
  - Kind: new (extensions). Status: missing today. Action class: report.
  - Serves: turn on what I need and know it works - measure jobs with run history; overlaps flagged (target 100% of overlapping intervals).
  - Acceptance: a report lists each job with its last runs, outcomes and duration, and flags overlaps
  - Edge: overlap detection by comparing run intervals per job, which the history view alone does not name (distinct from J-EXT-17 - 16 observes cron runs, 17 prevents overlapping runs)
  - Does not: does not do what J-EXT-17 does (stop a cron job from running twice at once)
  - Technical: benchmark pg_cron (src-cron-pgcron.md); SOTA src-cron-pgcron.md; check C-EXT-16.


- **J-EXT-17 stop a cron job from running twice at once**
  - What it does: stop a cron job from running twice at once
  - Kind: new (extensions). Status: missing today. Action class: recommend.
  - Serves: turn on what I need and know it works - measure delayed run reported (target 1); concurrent runs observed (target 0, pg_cron serializes).
  - Acceptance: a delayed run is reported with its reason, and an optional advisory lock guards the job body
  - Edge: a lock helper around the scheduled SQL, with the skip recorded where the operator sees it (distinct from J-EXT-16 - 17 locks a job against overlap, 16 reports what ran; an advisory lock inside the job body is this run's addition)
  - Does not: does not do what J-EXT-16 does (see whether my cron jobs ran, failed or overlapped)
  - Technical: benchmark pg_cron (src-cron-pgcron.md); SOTA src-cron-pgcron.md; check C-EXT-17.


- **J-EXT-18 find rows despite typos**
  - What it does: find rows despite typos
  - Kind: new (extensions). Status: missing today. Action class: report.
  - Serves: use vectors, graphs and text - measure recall of typo'd queries vs exact, with the threshold named; index used (target yes).
  - Acceptance: fuzzy matches are returned ranked by similarity, with a threshold named
  - Edge: a ranked similarity with a GIN index able to serve the operator, not a full scan (distinct from J-EXT-10 - 18 fuzzy text search, 10 fuses vector and keyword rankings)
  - Does not: does not do what J-EXT-10 does (know whether my keyword or my vector side is winning, and tune the blend)
  - Technical: benchmark pg_trgm (src-pg-trgm.md); SOTA src-pg-trgm.md; check C-EXT-18.


- **J-EXT-19 compare statement statistics before and after a change**
  - What it does: compare statement statistics before and after a change
  - Kind: new (extensions). Status: missing today. Action class: report.
  - Serves: keep performance from regressing - measure top movers by total time between snapshots; statements matched across restarts.
  - Acceptance: a snapshot of pg_stat_statements is taken, the change applied, another snapshot taken, and the top movers reported
  - Edge: a normalized diff (calls, total time, rows) that survives server restarts and parameter changes (distinct from J-EXT-10 - 19 diffs statement stats, 10 tunes a ranking)
  - Does not: does not do what J-EXT-10 does (know whether my keyword or my vector side is winning, and tune the blend)
  - Technical: benchmark pg_stat_statements (src-pg-stat-statements.md); SOTA src-pg-stat-statements.md; check C-EXT-19.


- **J-EXT-20 group points into hexagonal cells for aggregation and indexing**
  - What it does: group points into hexagonal cells for aggregation and indexing
  - Kind: new (extensions). Status: missing today. Action class: act.
  - Serves: use vectors, graphs and text - measure points per cell at the chosen resolution; h3 index used (target yes).
  - Acceptance: points are assigned an h3 cell at a chosen resolution and aggregated per cell
  - Edge: a resolution advisor from the expected points-per-cell, and an index on the h3 column (distinct from J-EXT-11 - 20 buckets points hexagonally, 11 advises the spatial index)
  - Does not: does not do what J-EXT-11 does (know which spatial index to build and whether it is being used)
  - Technical: benchmark h3-pg (src-h3-api.md); SOTA src-h3-api.md; check C-EXT-20.


- **J-EXT-22 recreate exactly this extension set, with versions, somewhere else**
  - What it does: recreate exactly this extension set, with versions, somewhere else
  - Kind: new (extensions). Status: missing today. Action class: act.
  - Serves: turn on what I need and know it works - measure extensions reproduced elsewhere / manifest entries (target 100%); impossible ones named (target all).
  - Acceptance: a manifest of enabled extensions and versions is exported, and applying it elsewhere reproduces the set or names the impossible ones
  - Edge: versions are pinned per database and the apply step reports mismatches instead of failing midway (distinct from J-EXT-03 - 22 reproduces a set, 03 resolves what creating it needs)
  - Does not: does not do what J-EXT-03 does (enable an extension whose dependencies are missing, and understand the failure)
  - Technical: benchmark psql (src-pg-createextension.md); SOTA src-pg-createextension.md; check C-EXT-22.


- **J-EXT-23 know which extension upgrade paths this wheel's prune mode removed**
  - What it does: know which extension upgrade paths this wheel's prune mode removed
  - Kind: new (extensions). Status: missing today. Action class: report.
  - Serves: keep extensions working across upgrades - measure update targets unreachable due to pruning (listed per extension).
  - Acceptance: a report lists, per extension, the update scripts present and the target versions unreachable because of pruning
  - Edge: the report is generated from the shipped script files, so it describes this wheel exactly, not a generic upstream (distinct from J-EXT-04 - 23 audits pruned update paths, 04 upgrades what is enabled)
  - Does not: does not do what J-EXT-04 does (upgrade every enabled extension to the new scripts and know which cannot)
  - Technical: benchmark PostgreSQL 18.6 (src-pg-createextension.md); SOTA src-pg-alterextension.md; check C-EXT-23.


- **J-EXT-24 go back to the previous extension version when the new one breaks**
  - What it does: go back to the previous extension version when the new one breaks
  - Kind: new (extensions). Status: missing today. Action class: recommend.
  - Serves: keep extensions working across upgrades - measure downgrade works again afterwards (target 1); downgrade paths found / needed.
  - Acceptance: the downgrade target is named, its path exists, and the extension works again afterwards
  - Edge: the previous version and its script path are recorded before the upgrade so a downgrade is possible (distinct from J-EXT-04 - 04 upgrades enabled extensions, 24 goes back after a bad upgrade)
  - Does not: does not do what J-EXT-04 does (upgrade every enabled extension to the new scripts and know which cannot)
  - Technical: benchmark PostgreSQL 18.6 (src-pg-alterextension.md); SOTA src-pg-alterextension.md; check C-EXT-24.


### testing


- **J-TST-01 use PostgreSQL in pytest with no setup**
  - What it does: use PostgreSQL in pytest with no setup
  - Kind: improve (testing). Status: exists today (documented, not yet checked). Action class: act.
  - Serves: use PostgreSQL in pytest with no setup - measure seconds to a first test database; setup failures (target 0).
  - Acceptance: fixtures hand the test a connection, a URI and a database; options configure the server
  - Edge: the server comes from the wheel, so no system PostgreSQL and no Docker is needed
  - Does not: Not a test framework: it provides the database and fixtures, not assertions or runners.
  - Technical: benchmark pytest-postgresql (src-pytest-postgresql-pypi.md); SOTA n/a; check C-TST-01.


- **J-TST-03 ship the app and have it work on a machine with no PostgreSQL**
  - What it does: ship the app and have it work on a machine with no PostgreSQL
  - Kind: improve (testing). Status: exists today (documented, not yet checked). Action class: act.
  - Serves: ship an app carrying its database - measure clean-machine install success (target 1); app starts its server (target 1).
  - Acceptance: the wheel installs and the app starts its own server on a clean machine
  - Edge: a larger extension set and operational features in the same wheel
  - Does not: Not a test framework: it provides the database and fixtures, not assertions or runners.
  - Technical: benchmark embedded-postgres (src-embedded-postgres-pypi.md); SOTA n/a; check C-TST-03.


- **J-TST-04 give every xdist worker its own isolated server**
  - What it does: give every xdist worker its own isolated server
  - Kind: new (testing). Status: missing today. Action class: act.
  - Serves: run tests in parallel safely - measure workers running concurrently at -n 4; cross-worker collisions (target 0); orphan servers after (target 0).
  - Acceptance: N workers run concurrently, each with its own data dir and sockets, and no cross-worker interference
  - Edge: isolation derived from the worker id, with orphan cleanup after a worker dies (distinct from J-TST-14 - 04 gives each worker its own server, 14 balances which tests each worker runs)
  - Does not: does not do what J-TST-14 does (split the suite across workers by measured duration, not by file count)
  - Technical: benchmark pytest-xdist (src-pytest-xdist.md); SOTA src-pytest-xdist.md; check C-TST-04.


- **J-TST-05 roll every test back so each starts from the same state**
  - What it does: roll every test back so each starts from the same state
  - Kind: improve (testing). Status: exists today (documented, not yet checked). Action class: act.
  - Serves: use PostgreSQL in pytest with no setup - measure writes surviving a test (target 0); schema and seed intact (target 100%).
  - Acceptance: the test's writes disappear afterwards while the schema and seeded data remain
  - Edge: savepoint-based nesting, so a test that commits inside still rolls back to the outer savepoint (distinct from J-DAT-19 - this job prevents a test's writes from persisting; J-DAT-19 detects a data difference)
  - Does not: does not do what J-DAT-19 does (know a migration moved all the data and exactly the data)
  - Technical: benchmark Django (src-django-testing.md); SOTA src-pg-savepoint.md; check C-TST-05.


- **J-TST-06 point Django's test database at the embedded server**
  - What it does: point Django's test database at the embedded server
  - Kind: improve (testing). Status: exists today (documented, not yet checked). Action class: act.
  - Serves: use PostgreSQL in pytest with no setup - measure suite pass rate with the embedded server and no external PostgreSQL (target 100%).
  - Acceptance: DATABASES carries the embedded URI and the suite runs with no external PostgreSQL
  - Edge: the settings injection respects Django's own test-database creation (test_<name>) instead of bypassing it
  - Does not: Not a test framework: it provides the database and fixtures, not assertions or runners.
  - Technical: benchmark Django (src-django-testing.md); SOTA src-django-testing.md; check C-TST-06.


- **J-TST-07 get an engine and session bound to the embedded server**
  - What it does: get an engine and session bound to the embedded server
  - Kind: improve (testing). Status: exists today (documented, not yet checked). Action class: report.
  - Serves: use PostgreSQL in pytest with no setup - measure engine/session tests passing; connections surviving teardown (target 0).
  - Acceptance: create_engine(pg_uri) yields a working engine, a session fixture commits and rolls back
  - Edge: the URL comes from the running server, and pool settings are chosen for tests (NullPool or rollback) (distinct from J-TST-36 - 07 binds an engine to the server, 36 chooses the pool that isolates tests)
  - Does not: does not do what J-TST-36 does (choose pooling that cannot leak state between tests)
  - Technical: benchmark SQLAlchemy (src-sqlalchemy-engine.md); SOTA src-sqlalchemy-engine.md; check C-TST-07.


- **J-TST-08 run my migrations up before a test and down after it, against a real database**
  - What it does: run my migrations up before a test and down after it, against a real database
  - Kind: improve (testing). Status: exists today (documented, not yet checked). Action class: recommend.
  - Serves: use PostgreSQL in pytest with no setup - measure migrations up (target head); downgrade back to base (target 1); schema diff after downgrade (target 0).
  - Acceptance: alembic upgrade head runs, the test runs, downgrade returns to base
  - Edge: each migration's downgrade is exercised, which create_all() never does
  - Does not: Not a test framework: it provides the database and fixtures, not assertions or runners.
  - Technical: benchmark Alembic (src-alembic.md); SOTA src-alembic.md; check C-TST-08.


- **J-TST-09 override the database dependency so an API test uses the embedded server**
  - What it does: override the database dependency so an API test uses the embedded server
  - Kind: improve (testing). Status: exists today (documented, not yet checked). Action class: act.
  - Serves: use PostgreSQL in pytest with no setup - measure overridden dependencies per test; overrides left set after (target 0).
  - Acceptance: app.dependency_overrides uses the embedded session, and the override is cleared afterwards
  - Edge: a real database behind the override (not a mock), cleaned per test
  - Does not: Not a test framework: it provides the database and fixtures, not assertions or runners.
  - Technical: benchmark FastAPI (src-fastapi-testing.md); SOTA src-fastapi-testing-deps.md; check C-TST-09.


- **J-TST-12 run the same tests with and without a system database service and know which path is exercised**
  - What it does: run the same tests with and without a system database service and know which path is exercised
  - Kind: new (testing). Status: missing today. Action class: act.
  - Serves: use PostgreSQL in pytest with no setup - measure matrix legs (embedded vs service) and pass rate per leg (target 100%).
  - Acceptance: the workflow declares a matrix and each leg states whether it used the embedded server or the service container
  - Edge: the matrix proves the embedded server is equivalent to a stock server on the same suite, a differential test (distinct from J-TST-13 - 12 compares the embedded server with a stock one, 13 proves the built wheel installs)
  - Does not: does not do what J-TST-13 does (prove the built wheel works after install, not just the source checkout)
  - Technical: benchmark GitHub Actions (src-gha-services.md); SOTA src-gha-services.md; check C-TST-12.


- **J-TST-13 prove the built wheel works after install, not just the source checkout**
  - What it does: prove the built wheel works after install, not just the source checkout
  - Kind: new (testing). Status: missing today. Action class: act.
  - Serves: ship an app carrying its database - measure wheel smoke pass rate per platform (target 100%); source-tree-only runs (target 0).
  - Acceptance: the wheel installs into a clean environment and a smoke test starts a server
  - Edge: the smoke test runs inside the built wheel's environment (CIBW_TEST), catching pginstall path bugs (distinct from J-TST-12 - 13 proves the wheel, 12 proves server equivalence)
  - Does not: does not do what J-TST-12 does (run the same tests with and without a system database service and know which path is exercised)
  - Technical: benchmark cibuildwheel (src-cibuildwheel.md); SOTA src-cibuildwheel.md; check C-TST-13.


- **J-TST-14 split the suite across workers by measured duration, not by file count**
  - What it does: split the suite across workers by measured duration, not by file count
  - Kind: new (testing). Status: missing today. Action class: act.
  - Serves: run tests in parallel safely - measure makespan at -n N vs even split (tolerance stated); worker imbalance.
  - Acceptance: a shard map from recorded durations balances the workers within a stated tolerance
  - Edge: durations recorded from this suite, re-balanced on request, with the makespan reported before and after (distinct from J-TST-04 - 14 balances tests across workers, 04 isolates their servers)
  - Does not: does not do what J-TST-04 does (give every xdist worker its own isolated server)
  - Technical: benchmark pytest-xdist (src-pytest-xdist.md); SOTA src-pytest-xdist.md; check C-TST-14.


- **J-TST-15 quarantine a flaky test without hiding a real bug**
  - What it does: quarantine a flaky test without hiding a real bug
  - Kind: new (testing). Status: missing today. Action class: recommend.
  - Serves: use PostgreSQL in pytest with no setup - measure quarantined tests with recorded history; expiry date.
  - Acceptance: the test is marked, its history recorded, and its database state reset between attempts
  - Edge: the quarantine list carries evidence (attempts, failure texts) and expires (distinct from J-TST-35 - 15 marks an individual flaky test, 35 measures resource growth over cycles)
  - Does not: does not do what J-TST-35 does (know the plugin does not leak processes, file descriptors or shared memory over a long run)
  - Technical: benchmark pytest-rerunfailures (src-pytest-rerunfailures.md); SOTA src-pytest-rerunfailures.md; check C-TST-15.


- **J-TST-16 catch an unintended change in a query's result shape or values**
  - What it does: catch an unintended change in a query's result shape or values
  - Kind: new (testing). Status: missing today. Action class: act.
  - Serves: use PostgreSQL in pytest with no setup - measure snapshot diffs accepted or rejected (target: every diff reviewed); silent updates (target 0).
  - Acceptance: the result is snapshotted and a diff shows exactly what changed, to be accepted or rejected
  - Edge: deterministic normalization (ordered rows, stable types) so the snapshot diff is meaningful (distinct from J-DAT-19 - 16 snapshots a query's output in a test, 19 compares two databases after a migration)
  - Does not: does not do what J-DAT-19 does (know a migration moved all the data and exactly the data)
  - Technical: benchmark pytest-snapshot (src-pytest-snapshot.md); SOTA src-pytest-snapshot.md; check C-TST-16.


- **J-TST-19 request exactly the extensions a test needs and get a database with them**
  - What it does: request exactly the extensions a test needs and get a database with them
  - Kind: improve (testing). Status: exists today (documented, not yet checked). Action class: act.
  - Serves: use PostgreSQL in pytest with no setup - measure requested extensions installed (target 100%); leakage to other tests (target 0).
  - Acceptance: a fixture creates them in the test database (or a template) and the test sees them installed
  - Edge: a per-test extension set on top of a template, not a global one
  - Does not: Not a test framework: it provides the database and fixtures, not assertions or runners.
  - Technical: benchmark PostgreSQL 18.6 (src-pg-createextension.md); SOTA src-pg-createextension.md; check C-TST-19.


- **J-TST-24 generate edge-case data instead of hand-writing three examples**
  - What it does: generate edge-case data instead of hand-writing three examples
  - Kind: new (testing). Status: missing today. Action class: act.
  - Serves: use PostgreSQL in pytest with no setup - measure counterexamples shrunk to minimal rows (target 1 per failure); inputs tried.
  - Acceptance: a property test runs generated inputs, and a counterexample is shrunk to a minimal failing row
  - Edge: generated values respect the schema's types, and the shrunk counterexample is inserted into the report as SQL (distinct from J-TST-25 - 24 generates inputs for a property, 25 measures whether tests would catch a mutant)
  - Does not: does not do what J-TST-25 does (know whether my tests would catch a bug, not just that they pass)
  - Technical: benchmark Hypothesis (src-hypothesis.md); SOTA src-hypothesis.md; check C-TST-24.


- **J-TST-25 know whether my tests would catch a bug, not just that they pass**
  - What it does: know whether my tests would catch a bug, not just that they pass
  - Kind: new (testing). Status: missing today. Action class: act.
  - Serves: use PostgreSQL in pytest with no setup - measure mutation score per helper; surviving mutants listed.
  - Acceptance: mutations of the helper are killed by the tests, and survivors are listed
  - Edge: mutation score per helper, with the surviving mutants shown as concrete missed bugs (distinct from J-TST-24 - 25 scores test strength, 24 generates the inputs)
  - Does not: does not do what J-TST-24 does (generate edge-case data instead of hand-writing three examples)
  - Technical: benchmark mutmut (src-mutmut.md); SOTA src-mutmut.md; check C-TST-25.


- **J-TST-26 find wrong results in my query layer by comparing against an oracle**
  - What it does: find wrong results in my query layer by comparing against an oracle
  - Kind: new (testing). Status: missing today. Action class: act.
  - Serves: use PostgreSQL in pytest with no setup - measure oracle disagreements found and minimized queries; false positives.
  - Acceptance: generated SQL runs against the server, and a disagreement between oracles is reported with the query
  - Edge: oracles suited to a real server (ternary logic, differential against a simpler model), not random text (distinct from J-TST-24 - 26 fuzzes SQL against oracles, 24 generates values for one property)
  - Does not: does not do what J-TST-24 does (generate edge-case data instead of hand-writing three examples)
  - Technical: benchmark SQLancer (src-sqlancer.md); SOTA src-sqlancer.md; check C-TST-26.


- **J-TST-27 assert database behaviour from inside the database**
  - What it does: assert database behaviour from inside the database
  - Kind: new (testing). Status: missing today. Action class: act.
  - Serves: use PostgreSQL in pytest with no setup - measure TAP assertions read by the runner (target 100%); unparsed output (target 0).
  - Acceptance: TAP assertions run in SQL and their results are read by the test runner
  - Edge: the assertion runs in the same transaction as the behaviour, so it sees what the server sees (distinct from J-TST-05 - 27 asserts inside the database, 05 rolls the test back)
  - Does not: does not do what J-TST-05 does (roll every test back so each starts from the same state)
  - Technical: benchmark pgTAP (src-pgtap.md); SOTA src-pgtap.md; check C-TST-27.


- **J-TST-28 pin the clock so now() and timestamps are reproducible**
  - What it does: pin the clock so now() and timestamps are reproducible
  - Kind: new (testing). Status: missing today. Action class: act.
  - Serves: use PostgreSQL in pytest with no setup - measure tests stable across a real date change (target 100%); clock sources pinned (target 2: client and SQL).
  - Acceptance: the Python clock is frozen and the timestamp injected into SQL is fixed, so the same assertions pass tomorrow
  - Edge: both clocks (Python and the SQL session's) are pinned consistently (distinct from J-TST-33 - 28 pins time, 33 interleaves two connections)
  - Does not: does not do what J-TST-33 does (reproduce a race between two connections deterministically)
  - Technical: benchmark freezegun (src-freezegun.md); SOTA src-pg-functions-datetime.md; check C-TST-28.


- **J-TST-29 fail the build when a query gets slower, not when it is slow**
  - What it does: fail the build when a query gets slower, not when it is slow
  - Kind: new (testing). Status: missing today. Action class: act.
  - Serves: keep performance from regressing - measure p95 per guarded query vs stored baseline; regressions beyond noise (target detected).
  - Acceptance: a benchmark runs, statistics are compared with a stored baseline, and a regression beyond the noise fails
  - Edge: the baseline is per machine class, so a laptop is not compared with CI (distinct from J-TST-30 - 29 fails on a regression, 30 reports a load)
  - Does not: does not do what J-TST-30 does (stress the server at a realistic concurrent load and keep the result)
  - Technical: benchmark pytest-benchmark (src-pytest-benchmark.md); SOTA src-pytest-benchmark.md; check C-TST-29.


- **J-TST-30 stress the server at a realistic concurrent load and keep the result**
  - What it does: stress the server at a realistic concurrent load and keep the result
  - Kind: new (testing). Status: missing today. Action class: act.
  - Serves: keep performance from regressing - measure TPS and p95 latency at stated clients/duration, with server settings recorded.
  - Acceptance: pgbench runs a workload at stated clients/duration, and latency and TPS are recorded with the settings
  - Edge: the embedded server's settings are recorded with the numbers, so a result can be reproduced (distinct from J-TST-29 - 30 measures a load, 29 gates it)
  - Does not: does not do what J-TST-29 does (fail the build when a query gets slower, not when it is slow)
  - Technical: benchmark pgbench (src-pgbench.md); SOTA src-pgbench.md; check C-TST-30.


- **J-TST-31 seed a database with plausible, referentially valid data**
  - What it does: seed a database with plausible, referentially valid data
  - Kind: new (testing). Status: missing today. Action class: act.
  - Serves: use PostgreSQL in pytest with no setup - measure rows per locale generated; FK violations (target 0); seed reproduces the dataset (target exact).
  - Acceptance: rows are generated per locale and inserted respecting foreign keys, with the seed recorded for reproducibility
  - Edge: referential integrity is enforced during generation, and the seed reproduces the dataset exactly (distinct from J-TST-37 - 31 generates data, 37 loads real data)
  - Does not: does not do what J-TST-37 does (load a real dump into the test database before the suite)
  - Technical: benchmark Faker (src-faker.md); SOTA src-faker.md; check C-TST-31.


- **J-TST-33 reproduce a race between two connections deterministically**
  - What it does: reproduce a race between two connections deterministically
  - Kind: new (testing). Status: missing today. Action class: act.
  - Serves: test my app against database failures - measure interleavings run; conflicting outcomes observed (target exactly 1 per case).
  - Acceptance: two sessions interleave at a controlled point, and exactly one of the conflicting outcomes happens
  - Edge: a barrier between the two sessions, not a sleep, and the interleaving is stated in the test (distinct from J-TST-28 - 33 interleaves two connections, 28 pins the clock)
  - Does not: does not do what J-TST-28 does (pin the clock so now() and timestamps are reproducible)
  - Technical: benchmark psql (src-pg-transaction-iso.md); SOTA src-pg-transaction-iso.md; check C-TST-33.


- **J-TST-34 prove an upgrade from the previous wheel keeps a user's data and tests green**
  - What it does: prove an upgrade from the previous wheel keeps a user's data and tests green
  - Kind: new (testing). Status: missing today. Action class: recommend.
  - Serves: use PostgreSQL in pytest with no setup - measure old-wheel cluster upgraded (target 1); suite pass rate after (target 100%); data comparison (target exact).
  - Acceptance: a cluster created by the old version is upgraded, the suite runs against it, and the data matches
  - Edge: the old wheel is installed from a release, not from the source tree, so the test exercises the real upgrade path (distinct from J-DAT-30 - 34 tests the upgrade path from the previous wheel, 30 performs an upgrade)
  - Does not: does not do what J-DAT-30 does (upgrade a major version with my data)
  - Technical: benchmark pg_upgrade (src-pg-upgrade.md); SOTA src-pg-upgrade.md; check C-TST-34.


- **J-TST-35 know the plugin does not leak processes, file descriptors or shared memory over a long run**
  - What it does: know the plugin does not leak processes, file descriptors or shared memory over a long run
  - Kind: new (testing). Status: missing today. Action class: report.
  - Serves: keep running without a babysitter - measure fd, process and SysV deltas after N cycles (target flat within noise).
  - Acceptance: fd counts, process counts and SysV segment counts before and after a soak stay flat
  - Edge: the resources are counted across cycles, with the postmaster count asserted after each (distinct from J-TST-15 - 35 measures resources over cycles, 15 quarantines one flaky test)
  - Does not: does not do what J-TST-15 does (quarantine a flaky test without hiding a real bug)
  - Technical: benchmark pytest-leaks (src-tool-pytest-leaks.md); SOTA src-tool-pytest-leaks.md; check C-TST-35.


- **J-TST-36 choose pooling that cannot leak state between tests**
  - What it does: choose pooling that cannot leak state between tests
  - Kind: new (testing). Status: missing today. Action class: act.
  - Serves: run tests in parallel safely - measure connections surviving a test (target 0); pool class asserted.
  - Acceptance: the pool class is right for the test (NullPool or a rolled-back connection), and a test proves no connection survives
  - Edge: the choice is asserted by a leak test, not left to the user's memory (distinct from J-TST-04 - 36 isolates connections per test, 04 isolates servers per worker)
  - Does not: does not do what J-TST-04 does (give every xdist worker its own isolated server)
  - Technical: benchmark SQLAlchemy (src-sqlalchemy-engine.md); SOTA src-sqlalchemy-engine.md; check C-TST-36.


- **J-TST-37 load a real dump into the test database before the suite**
  - What it does: load a real dump into the test database before the suite
  - Kind: new (testing). Status: missing today. Action class: recommend.
  - Serves: use PostgreSQL in pytest with no setup - measure restored row counts vs the archive (target 100%); restore time.
  - Acceptance: a custom-format archive restores into the test database and the row counts match the archive's
  - Edge: the wrapper verifies the restored counts against the archive instead of trusting the exit code (distinct from J-DAT-22 - 37 loads a realistic dump for tests, 22 clones a database for an experiment)
  - Does not: does not do what J-DAT-22 does (clone a database quickly for an experiment or a test)
  - Technical: benchmark pg_restore (src-pg-restore.md); SOTA src-pg-restore.md; check C-TST-37.


- **J-TST-38 notice a test that generates far more WAL than it should**
  - What it does: notice a test that generates far more WAL than it should
  - Kind: new (testing). Status: missing today. Action class: act.
  - Serves: know the disk budget before it fills - measure WAL bytes per test vs budget; offenders named (target all over budget).
  - Acceptance: WAL bytes before and after are compared, and a per-test budget fails the offender
  - Edge: a per-test WAL budget attributed to the test, not a global server counter (distinct from J-SRV-06 - 38 budgets WAL per test, 6 predicts WAL growth for the server's disk)
  - Does not: does not do what J-SRV-06 does (know before the disk fills whether WAL growth will exhaust it)
  - Technical: benchmark pgbench (src-pgbench.md); SOTA src-pg-wal-config.md; check C-TST-38.

## Full specifications (highest-opportunity capabilities)

The entries above are the index (one line per job, generated). These are the full specifications for the highest-opportunity jobs, in the order a reader should meet them; the rest get theirs as the run reaches them.

### J-DAT-03 Prove a backup restores

- **The problem, with evidence.** A backup that has never been restored is a file, not a backup. The product verifies a manifest (`verify_backup`) but the only real proof is executing a restore; the archived pgBackRest documentation sells restore as its own step, and the PostgreSQL docs say a base backup is useless without the WAL that follows it.
- **The user and the moment.** An operator, minutes before a risky migration, wanting to know the safety net exists - not after the migration failed.
- **The experience, step by step.** `pg.backup()` writes an archive; `pg.restore_drill()` restores it into a scratch cluster, starts it, runs a caller-supplied consistency query (default: `select 1` plus the table count of the source), stops and deletes the scratch cluster, and returns a verdict with the target LSN and elapsed seconds. Edge cases: no archive (fail: nothing to drill), corrupt archive (fail naming the first bad segment), scratch cluster cannot start (fail with the start error, archive kept), disk too small (fail before copying, with the needed bytes). Nothing is deleted that the drill did not create.
- **Acceptance criteria.** The backup verifies and a restored server answers a consistency query (target.yaml J-DAT-03 `done`).
- **The metric and target.** Restores executed per backup taken: 100%.
- **Non-goals.** Does not repair a bad backup, does not keep the restored cluster, and does not replace pgBackRest for production retention.
- **Technical design.** Base backup plus archived WAL into a temporary cluster (`basebackup`, `archive_to`, `restore_to_point` machinery); a scratch data dir and socket dir under the server's runtime directory; the verdict is an object with `ok`, `target_lsn`, `seconds`, `error`.
- **Open questions.** Should the drill run automatically after every backup (cost: a full restore) or on request? Should it be skipped when the archive is on a different filesystem?

### J-SRV-03 Know why a start failed and what to do

- **The problem, with evidence.** A failed start today surfaces as a raw command dump (the archived pgserver issue #6 shows an initdb traceback as the user's first contact). pg_ctl reports per-operation errors with no cause class.
- **The user and the moment.** A developer on a fresh machine whose first `get_server()` fails, with a wall of subprocess output and no idea whether the problem is permissions, a port, a stale pid or missing binaries.
- **The experience.** On failure, one error object: `phase` (initdb | start | readiness), `cause` (permissions | port_in_use | stale_pid | live_server | missing_binaries | shared_memory | locale | unknown), the next action in words, and the evidence lines that led to it. Edge cases: the log is unreadable (cause unknown, evidence says so), two causes at once (primary plus secondary list), the server started but readiness timed out (phase readiness, probe result attached).
- **Acceptance criteria.** The error names phase, cause class and next action.
- **The metric.** Share of injected failure classes whose error names phase and cause: 100% (one check per class).
- **Non-goals.** Does not repair the failure (except where PostgreSQL itself recovers, like crash recovery); does not hide the raw log (it points to it).
- **Technical design.** Read the log tail and the process state; classify with ordered rules; a `StartFailure` error class in the error taxonomy. The owner implemented a first version in `98b10fc`.
- **Open questions.** Which cause classes can be injected deterministically in a test on macOS?

### J-EXT-04 Upgrade every enabled extension and know which cannot

- **The problem, with evidence.** A wheel upgrade can move an extension's script set; `ALTER EXTENSION ... UPDATE` needs an update path from the installed version, and the wheel's prune mode can remove scripts. Nothing tells the user which extensions are stuck.
- **The user and the moment.** An operator who just installed a new wheel, with databases from the old one, needing to know before their app hits a missing function.
- **The experience.** `pg.extension_upgrade_report()` lists, per database, every enabled extension with installed and available versions and one of: `current`, `upgradable to X`, `no path from Y (scripts pruned or missing)`. `pg.upgrade_extensions(dry_run=True)` returns the same list; `dry_run=False` executes the updates and re-reports. Edge cases: a database nobody can connect to (reported, not skipped silently), an extension whose update fails (recorded with the server's error, the rest continue), a database with an extension the wheel no longer carries (named as orphaned).
- **Acceptance criteria.** Each enabled extension is at its target version or named as un-upgradable with the reason.
- **The metric.** Enabled extensions at target version after upgrade: 100%, or named with a reason.
- **Non-goals.** Does not install extensions the wheel does not carry, does not downgrade (J-EXT-24 owns that), and does not modify a database it was not given.
- **Technical design.** `pg_extension` vs `pg_available_extension_versions` per database; `ALTER EXTENSION ... UPDATE` per extension in a transaction; a report object per database.
- **Open questions.** Should the default be dry-run or execute? How to treat a database in the cluster that is in recovery?

### J-DAT-04 Restore to a point in time on Windows

- **The problem, with evidence.** PITR is POSIX-tested only (HANDOFF open item); `archive_to` writes a shell `archive_command`, and the Windows command syntax differs (the PostgreSQL docs give the `copy` form).
- **The user and the moment.** A Windows developer who lost a table and is told the feature exists but does not work there.
- **The experience.** `archive_to` chooses the platform's command form and quotes it correctly; `restore_to_point` works or raises a named unsupported-platform error before touching anything. Edge cases: a path with spaces (quoted), a path with a drive letter (the Windows escape), a target the archive cannot reach (named gap).
- **Acceptance criteria.** Executed on Windows, or an unexecuted entry naming the harness (HANDOFF's CI Windows lane).
- **The metric.** Windows coverage: executed, or an unexecuted entry naming the harness - no silent claim.
- **Non-goals.** Does not add TLS or a Windows service wrapper.
- **Technical design.** The `archive_command` is a shell command; on Windows `copy "%p" "C:\\archive\\%f"` (doubled backslashes, the docs' example). The restore command reads from the same directory. Tests use a temp path with a space.
- **Open questions.** Does the Windows CI lane have enough disk for a PITR drill?

## Out of scope for this run

- **MCP agent surface, fixture-graph validation, offline test mode.** Considered as new capabilities and dropped from this run: no user evidence shows the pain (the foundation reviewer named them as cleverness), so they wait for evidence rather than shipping on plausibility.

- **PyPI publication.** An owner action (needs a trusted publisher registered on pypi.org). Recorded in the run report, not done here.
- **musllinux wheels.** A second toolchain for GEOS/PROJ/AGE, a packaging project rather than a capability.
- **A TLS-enabled build.** The current build is `--without-openssl`; enabling it changes the shipped binaries, a build project with its own review.
- **Splitting extension wheels.** Deferred until size complaints exist; no evidence yet.
