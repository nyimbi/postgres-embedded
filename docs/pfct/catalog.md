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
| database | minimise time to a ready server | 9 | 4 | high | seconds from import to a connectable URI (p50/p95) |
| database | minimise the chance of corrupting a data directory | 10 | 5 | high | failed starts that leave a corrupt data directory (must be 0) |
| database | know why a start failed and what to do | 8 | 1 | highest | share of injected failures whose error names the cause class (target 100%) |
| database | keep running without a babysitter | 6 | 3 | medium | restarts after a killed postmaster; uptime |
| database | know the disk budget before it fills | 8 | 2 | high | warned margin in GB before exhaustion; false-warning rate |
| database | get correct rows and types back | 10 | 8 | low | type-fidelity checks passing; named errors for unsupported types |
| database | prove a backup restores | 10 | 3 | highest | restores executed per backup taken (target 100%) |
| database | recover to a point in time | 9 | 2 | highest | PITR drills passing; recovery time in seconds |
| database | move data in and out safely | 8 | 6 | medium | round-trip row counts equal; selective restores exact |
| database | find the blocking query | 7 | 1 | high | seconds to name the root blocker |
| toolkit | turn on what I need and know it works | 9 | 5 | high | extensions created per requested; smoke calls passed |
| toolkit | use vectors, graphs and text | 7 | 4 | medium | recall@k against exact search; cypher round-trips |
| toolkit | keep extensions working across upgrades | 8 | 1 | highest | extensions still loading after an upgrade (target 100%) |
| toolkit | use PostgreSQL in pytest with no setup | 9 | 5 | high | seconds to a first test database; setup failures |
| toolkit | run tests in parallel safely | 7 | 1 | high | cross-worker collisions at -n 4 (target 0) |
| toolkit | ship an app carrying its database | 8 | 4 | high | clean-machine install success |
| database | test my app against database failures | 7 | 1 | high | app error handling exercised at named injection points |
| database | configure access safely | 9 | 3 | high | hba/role matrix passes; no trust rule reachable off-loopback |
| database | work comfortably in the client | 6 | 2 | medium | interactive psql has line editing and history (or its absence is stated) |
| toolkit | trust my tests | 8 | 3 | high | mutation score and oracle disagreements reported per run |
| toolkit | determinism for my tests | 7 | 2 | high | the same assertions pass across a date change and repeated runs |
| toolkit | realistic data for my tests | 6 | 3 | medium | foreign-key violations 0; the seed reproduces the dataset |
| database | coordinate concurrent work | 7 | 2 | high | leaked advisory locks after exit 0; deadlocks attributed |
| database | move between PostgreSQL versions safely | 8 | 2 | high | upgrade drill passes; post-upgrade suite green |
| database | keep performance from regressing | 8 | 2 | high | p95 per guarded query against a stored baseline |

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

### database pool

74 jobs in the target plus the following candidates:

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
- crash-recovery verdict | inversion | kept (J-SRV-24)
- read-only exploration mode | inversion | kept (J-SRV-26)
- log rotation and retention | outcome | kept (J-SRV-25)
- detached supervisor | outcome | kept (J-SRV-23)
- pre-warmed cluster template | ideal final result | kept (J-SRV-37)
- port selection | outcome | kept (J-SRV-30)
- unprivileged start | non-consumption | kept (J-SRV-29)
- Windows wheel | non-consumption | kept (J-SRV-34)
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
- logical replication subscriber | technology push | rejected | an independent writable cluster with its own lifecycle
- amcheck audit | integrity | reclassified improve | it ships
- checksum verification | integrity | reclassified improve | it ships
- database branching | ergonomics | reclassified improve | new_database ships
- copy_out export | ergonomics | reclassified improve | it ships
- parallel dump | performance | reclassified improve | it ships
- driver-correct DSN forms | ergonomics | kept (J-SRV-28)
- CDC consumer | technology push | kept (J-DAT-25)
- warm standby | technology push | kept (J-DAT-26)
- pg_squeeze | analogy | rejected | online table rewrite, pg_repack is the benchmark
- tablespace relocation | inversion | kept as J-DAT-31
- statement_timeout advice | correctness | rejected | a server setting, not a wrapper job
- idle_in_transaction timeout | correctness | rejected | a server setting, not a wrapper job
- pg_dump directory format | outcome | kept as J-DAT-07
- pg_stat_io telemetry | performance | rejected | server-level counters, no job asks for them
- pg_waldump inspection | inversion | merged into J-DAT-28
- pg_controldata inspection | inversion | rejected | read-only information, no job asks for it
- pg_resetwal | inversion | rejected | dangerous, outside a review's safe surface
- pg_archivecleanup | outcome | rejected | archive retention is J-DAT-21
- pg_test_timing | performance | rejected | not a user job
- pg_isready | outcome | rejected | superseded by start readiness
- oid2name | analogy | rejected | no job
- vacuumdb / reindexdb | outcome | kept as J-DAT-14 and J-SRV-09
- createdb / dropdb | outcome | rejected | database CRUD already exists
- pg_rewind | inversion | rejected | standby promotion is J-DAT-26
- pg_recvlogical | technology push | rejected | the CDC job is J-DAT-25
```


### toolkit pool

54 jobs in the target plus the following candidates:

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


This record is reconstructed from the run's own history (jobs written, merged, reclassified or rejected during the review rounds), not from a contemporaneous list: the research brief asks for a pool of 40 candidates per domain and this is the closest honest reconstruction. Pool sizes by domain: database 136, toolkit 124

## Non-goals

- A TLS-enabled build (the current wheel is `--without-openssl`; a build project with its own review).
- musllinux wheels (a second toolchain for GEOS/PROJ/AGE).
- Split extension wheels (deferred until size complaints exist).
- A web UI or hosted service: this is a library and CLI.
- Multi-node clustering or replication management beyond a local warm standby.
- An async facade (no user has asked).
- PyPI publication itself: an owner action, reported not done.

## Jobs

The jobs are the generated index further down (one entry per target job, grouped by domain) and the gap audit (`gap-audit.md`) for today's status of each against the code and tests. This file no longer keeps a second hand-maintained table, which is what drifted from the target in earlier reviews.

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

**Technical.** The lifecycle lives in `postgres_server.py` (2,984 lines, `get_server` alone 157 lines). Risk: the readiness timeout and the stale-pid path.

### Query, dump and restore (J-DAT-01, J-DAT-02, J-DAT-03, J-DAT-06)

**What it does.** `rows()` runs `psql` with JSON aggregation; `execute()`/`transaction()` use one cached DBAPI connection; dump/restore helpers wrap the PostgreSQL tools; `backup()` plus `verify_backup()` prove a backup; databases can be created and branched.

**Does not.** Replace a driver for high-throughput OLTP, guarantee JSON for types without a JSON cast (it names the type instead), or encrypt backups at rest by itself.

**Status.** Works per README and code. **This run:** improve (error surfaces, JSON-cast limits, backup restore executed in a test).

**Serves.** Outcomes "get correct rows and types back", "prove a backup restores". Evidence: README Running SQL section; HANDOFF tradeoffs 9-11.

**Success.** A backup is restored into a fresh server by a test; a type without a JSON cast fails with a named error, not a traceback.

**Acceptance.** Executed checks for each helper, including the failure states (empty result, bad SQL, restore to a fresh dir).

**Technical.** `rows()` goes through `json_agg` (AGE's `agtype` has no JSON cast: documented). Backup/PITR live in `postgres_server.py`.

### Point-in-time recovery and upgrades (J-DAT-04, J-DAT-30)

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


## Job index (generated)

One entry per target job, grouped by domain. Generated from `target.yaml`, `measures.yaml` and `non_goals.yaml`; regenerate rather than edit.


### database


- **J-SRV-01 run a real PostgreSQL with no server install and no container runtime**
  - Actor: developer or CI runner. Trigger: the application needs a database.
  - Kind: improve (database); exists today (documented, not yet checked). Action: act.
  - Serves: minimise time to a ready server - measure p95 seconds from call to a connectable URI; postmasters after stop = 0.
  - Acceptance: a server is running, ready, and its URI is returned; stopping it leaves no process behind
  - Technical: the 57-extension set, backup/PITR/upgrade/supervision beyond the ancestor, and a measured readiness contract instead of a documented one Benchmark pgserver (src-pgserver-pypi.md); SOTA n/a; check C-SRV-01.
  - Does not: does not manage a remote server or a system PostgreSQL; it runs only the bundled one in this process


- **J-SRV-02 share one server across a process and stop it safely across processes**
  - Actor: developer embedding PostgreSQL in two libraries at once. Trigger: two independent libraries call get_server on the same data directory.
  - Kind: improve (database); exists today (documented, not yet checked). Action: act.
  - Serves: minimise the chance of corrupting a data directory - measure postmasters while two processes hold handles = 1; after the last release = 0.
  - Acceptance: exactly one postmaster exists while any handle is alive, and the last handle stops it
  - Technical: an executed two-process test, stale-handle reaping and shared-memory reaping after the count reaches zero Benchmark pgserver (src-pgserver-pypi.md); SOTA n/a; check C-SRV-02.
  - Does not: does not coordinate servers across machines (local processes only)


- **J-SRV-03 know why the server did not start, from the error, without reading logs**
  - Actor: developer on a broken install. Trigger: get_server raises or times out.
  - Kind: improve (database); exists today (documented, not yet checked). Action: report.
  - Serves: know why a start failed and what to do - measure share of injected failure classes whose error names phase, cause and next action (target 100%).
  - Acceptance: the error names the phase (initdb, start, readiness), the cause class (permissions, port, stale pid, missing binaries) and the next action
  - Technical: a structured cause taxonomy over the log and process state, proven by injecting each failure (distinct from J-SRV-18 - this job diagnoses a broken install (permissions, missing binaries); J-SRV-18 identifies a blocking resource (lock, pid, port)) Benchmark pg_ctl (src-pg-ctl.md); SOTA n/a; check C-SRV-03.
  - Does not: does not repair the failure (except where PostgreSQL recovers), and does not hide the raw log


- **J-SRV-04 make the database fail on purpose at a chosen moment and prove the app survives it**
  - Actor: developer testing an application's failure handling. Trigger: the app must be tested against database crashes.
  - Kind: new (database); no product does it. Action: act.
  - Serves: test my app against database failures - measure injection points that produce the documented error and recover (target 3 of 3).
  - Acceptance: the server dies at the chosen point (start, mid-query, checkpoint), the app sees the documented error, and recovery succeeds
  - Technical: named injection points tied to the lifecycle (not random kills), a steady-state assertion around each, and a recorded recovery verdict (distinct from J-SRV-24 - 04 injects a failure on purpose, J-SRV-24 reconstructs one after the fact) Benchmark Jepsen (src-jepsen.md); SOTA src-chaos-principles.md; check C-SRV-04.
  - Does not: does not do what J-SRV-24 does (know the server recovered safely before I trust it again)


- **J-SRV-05 watch the server's health with the monitoring stack I already have**
  - Actor: operator running the server for a long time. Trigger: a Prometheus-family collector exists.
  - Kind: improve (database); exists today (documented, not yet checked). Action: report.
  - Serves: keep running without a babysitter - measure scrape-parseable metric families exposed (target >= 6).
  - Acceptance: the server exposes counters and gauges (connections, WAL bytes, disk, uptime, checkpoint pressure) at a scrapeable endpoint
  - Technical: an OpenMetrics-compatible exposition with the embedded-server fields as first-class metric names, not a generic exporter bolted on Benchmark postgres_exporter (src-tool-postgres-exporter.md); SOTA src-prometheus-exposition.md; check C-SRV-05.
  - Does not: does not replace Prometheus or Grafana; it exposes the metrics


- **J-SRV-06 know before the disk fills whether WAL growth will exhaust it**
  - Actor: operator. Trigger: a long transaction or a busy load runs.
  - Kind: new (database); no product does it. Action: report.
  - Serves: know the disk budget before it fills - measure predicted WAL ceiling vs actual peak error (target <= 10%); warning margin in MB.
  - Acceptance: an advisor reports the checkpoint-based WAL ceiling (max_wal_size), current WAL usage, and a warning with the margin left
  - Technical: predicts from the server's own settings (checkpoint_timeout, max_wal_size) and measured WAL rate rather than a static disk check (distinct from J-DAT-33 - 06 predicts WAL growth from settings, J-DAT-33 proves the archive is continuous) Benchmark postgres_exporter (src-tool-postgres-exporter.md); SOTA src-pg-wal-config.md; check C-SRV-06.
  - Does not: does not do what J-DAT-33 does (know my WAL archive is continuous and readable before I need to restore)


- **J-SRV-07 stop the server without cutting off work in flight**
  - Actor: operator stopping a production-ish local server. Trigger: cleanup or stop is requested while sessions are open.
  - Kind: gap (database); a competitor does it, we do not. Action: act.
  - Serves: keep running without a babysitter - measure seconds from stop request to server gone; sessions cut before the timeout (target 0).
  - Acceptance: new connections are refused, existing sessions finish (bounded by a timeout), then the server stops
  - Technical: the smart-to-fast sequence as one call, with the wait observed and the escalated mode reported (distinct from J-SRV-23 - 07 drains connections before a stop, 23 keeps the server running) Benchmark pg_ctl (src-pg-ctl.md); SOTA src-pg-shutdown.md; check C-SRV-07.
  - Does not: does not do what J-SRV-23 does (keep the server supervised even when my Python process exits)


- **J-SRV-08 know my authentication setup is unsafe before someone else connects**
  - Actor: developer exposing the server beyond loopback. Trigger: the server listens on a non-loopback host.
  - Kind: new (database); no product does it. Action: report.
  - Serves: configure access safely - measure unsafe facts reported per unsafe fixture (target 100%).
  - Acceptance: a report names trust-auth exposure, missing password encryption and weak hba rules, with the exact lines
  - Technical: parses the actual hba file and listener state and cross-checks them (a trust rule only matters if the address is reachable) (distinct from J-SRV-27 - 08 audits authentication exposure, 27 sets up access to begin with) Benchmark PostgreSQL 18.6 (src-pg-hba.md); SOTA src-pg-hba.md; check C-SRV-08.
  - Does not: does not do what J-SRV-27 does (create a role, set its password and let it connect)


- **J-SRV-09 know whether a locale or collation change will silently invalidate my text indexes**
  - Actor: operator upgrading a wheel. Trigger: a new version or a platform libc upgrade is installed.
  - Kind: new (database); no product does it. Action: recommend.
  - Serves: minimise the chance of corrupting a data directory - measure affected indexes named / affected indexes present (target 100%).
  - Acceptance: a check compares the cluster's provider/locale against the current default and names affected indexes before any upgrade
  - Technical: a before-upgrade comparison of the collation actually stored per database against the new default, with EXISTS queries over pg_index using text types (distinct from J-SRV-10 - 09 detects a silent collation hazard, 10 enables a collation feature) Benchmark pg_upgrade (src-pg-upgrade.md); SOTA src-pg-collation.md; check C-SRV-09.
  - Does not: does not do what J-SRV-10 does (search case-insensitively without LOWER() indexes everywhere)


- **J-SRV-10 search case-insensitively without LOWER() indexes everywhere**
  - Actor: developer building search over user text. Trigger: a text column must match regardless of case.
  - Kind: gap (database); a competitor does it, we do not. Action: act.
  - Serves: get correct rows and types back - measure case-insensitive matches through the collation (target 100%).
  - Acceptance: a nondeterministic collation exists in the database and a query using it matches across case
  - Technical: one call creates the nondeterministic collation and an index, and a test proves the index is used by the query (distinct from J-SRV-09 - 10 enables case-insensitive matching, 09 detects when a collation change breaks indexes) Benchmark citext (src-pg-citext.md); SOTA src-pg-collation.md; check C-SRV-10.
  - Does not: does not do what J-SRV-09 does (know whether a locale or collation change will silently invalidate my text indexes)


- **J-SRV-12 find which query is blocking which, and who holds the lock**
  - Actor: developer debugging a slow app. Trigger: a query hangs.
  - Kind: gap (database); a competitor does it, we do not. Action: report.
  - Serves: find the blocking query - measure root blocker named correctly in staged lock scenarios (target 100%).
  - Acceptance: a report shows the blocked pid, its wait event, the blocking pid, the lock, and the SQL of both
  - Technical: one call that names the root blocker and shows each participant's SQL, which the function alone does not give (distinct from J-SRV-18 - 12 finds the query blocker, 18 a start blocker) Benchmark pg_activity (src-tool-pgactivity.md); SOTA src-pg-locks-view.md; check C-SRV-12.
  - Does not: does not do what J-SRV-18 does (find out which lock, pid or port is blocking me and what to do)


- **J-SRV-16 keep each server's sockets apart and clean up the ones nobody owns**
  - Actor: developer running several servers on one machine. Trigger: two servers start, or a process dies leaving a socket dir.
  - Kind: new (database); no product does it. Action: act.
  - Serves: keep running without a babysitter - measure orphan socket dirs found after a kill (target 1 of 1); socket collisions (target 0).
  - Acceptance: each server has its own socket directory; orphaned directories from dead servers are identified and removable
  - Technical: a path-length-safe per-server directory plus ownership detection (both this run's design on top of the documented setting) (distinct from J-SRV-18 - 16 allocates an isolated socket dir, 18 diagnoses a collision) Benchmark PostgreSQL 18.6 (src-pg-runtime-config.md); SOTA src-pg-runtime-config.md; check C-SRV-16.
  - Does not: does not do what J-SRV-18 does (find out which lock, pid or port is blocking me and what to do)


- **J-SRV-17 run clusters of different versions side by side and move data between them deliberately**
  - Actor: developer needing two PostgreSQL majors at once. Trigger: a wheel upgrade or a second major is installed.
  - Kind: improve (database); exists today (documented, not yet checked). Action: recommend.
  - Serves: move between PostgreSQL versions safely - measure versions serving simultaneously (target 2); wrong-binary starts refused (target 100%).
  - Acceptance: both versions run from their own binaries, and a planned upgrade path is named with its binaries
  - Technical: per-cluster version detection and a refusal to start a cluster with the wrong binaries (PostgreSQL itself only complains late) (distinct from J-SRV-22 - 17 makes a version move deliberate, 22 bounds connections) Benchmark pg_upgrade (src-pg-upgrade.md); SOTA src-pg-upgrade.md; check C-SRV-17.
  - Does not: does not do what J-SRV-22 does (cap how many connections the server accepts and get a clear error past the cap)


- **J-SRV-18 find out which lock, pid or port is blocking me and what to do**
  - Actor: developer whose server will not start. Trigger: start fails.
  - Kind: new (database); no product does it. Action: recommend.
  - Serves: know why a start failed and what to do - measure blocked-resource classes named correctly across 4 injected cases (target 100%).
  - Acceptance: the report names the blocking resource (stale postmaster.pid, live postmaster, port in use, socket in use) and the exact safe action
  - Technical: distinguishes a stale pid from a live one by probing the process, and a port from a socket, with a decision per case (distinct from J-SRV-12 - 18 explains why a start failed, 12 why a query waits) Benchmark pg_ctl (src-pg-ctl.md); SOTA src-pg-ctl.md; check C-SRV-18.
  - Does not: does not kill an arbitrary process or delete a live data directory


- **J-SRV-19 change a setting, prove it took effect, and undo it if it did not**
  - Actor: operator changing settings. Trigger: reconfigure is called.
  - Kind: improve (database); exists today (documented, not yet checked). Action: recommend.
  - Serves: keep running without a babysitter - measure effective value after apply = requested; rollback restores the snapshot byte-identically.
  - Acceptance: the pre-change config is snapshotted, the setting is applied, the effective value is read back, and a failure restores the snapshot
  - Technical: a stored snapshot and automatic rollback on failure (SHOW read-back is PostgreSQL's own), which ALTER SYSTEM does not give Benchmark PostgreSQL 18.6 (src-pg-config-setting.md); SOTA src-pg-config-setting.md; check C-SRV-19.
  - Does not: does not choose or tune the setting values


- **J-SRV-20 recover from a half-initialised data directory instead of a confusing failure**
  - Actor: developer after a crash during first start. Trigger: a process dies during initdb.
  - Kind: new (database); no product does it. Action: recommend.
  - Serves: minimise the chance of corrupting a data directory - measure partial-init cases recovered with the action named (target 100%).
  - Acceptance: the next start detects the partial init (no PG_VERSION or a lock without server) and either completes or re-inits, saying which
  - Technical: a completeness test for a cluster directory before trusting it, with an explicit, logged re-init instead of silent deletion (distinct from J-SRV-24 - 20 recovers a half-initialised directory, 24 reports crash recovery) Benchmark pg_ctl (src-pg-ctl.md); SOTA src-paper-crashconsistency.md; check C-SRV-20.
  - Does not: does not do what J-SRV-24 does (know the server recovered safely before I trust it again)


- **J-SRV-21 restart a server exactly as it was last started**
  - Actor: developer returning to a server started earlier. Trigger: the process was restarted or the machine rebooted.
  - Kind: gap (database); a competitor does it, we do not. Action: act.
  - Serves: minimise time to a ready server - measure replayed start equal to the previous command line (target 100%).
  - Acceptance: the stored start command is validated against the live cluster (version, pid, socket, port) before replay, and a mismatch is refused with the difference named
  - Technical: reads postmaster.opts and validates it against the live cluster before replaying, instead of trusting it blindly (distinct from J-DAT-34 - 21 replays the last start, J-DAT-34 verifies a backup chain) Benchmark pg_ctl (src-pg-ctl.md); SOTA src-pg-ctl.md; check C-SRV-21.
  - Does not: does not do what J-DAT-34 does (take an incremental backup and know the chain restores)


- **J-SRV-22 cap how many connections the server accepts and get a clear error past the cap**
  - Actor: operator of a small single-node service. Trigger: a load generator opens more connections than the machine can serve.
  - Kind: improve (database); exists today (documented, not yet checked). Action: act.
  - Serves: keep running without a babysitter - measure connections refused past the cap with a named error; admin connection still succeeds (target 1).
  - Acceptance: past a configured cap, new connections fail with a named error and the current count, while existing work continues
  - Technical: a named error carrying the current count before the connection is attempted, where the server's own error is generic Benchmark PostgreSQL 18.6 (src-pg-runtime-config.md); SOTA src-pg-runtime-config.md; check C-SRV-22.
  - Does not: does not provide admission control for other services


- **J-SRV-23 keep the server supervised even when my Python process exits**
  - Actor: operator of a long-running single-node service. Trigger: the embedding process dies.
  - Kind: gap (database); a competitor does it, we do not. Action: act.
  - Serves: keep running without a babysitter - measure restarts after kills; seconds for the stop command to end the supervisor (target <= 5).
  - Acceptance: a detached supervisor keeps restarting the postmaster, and a stop command ends it cleanly
  - Technical: zero-configuration single node with a stop command and a status file (distinct from J-SRV-07 - 23 keeps the server running detached, 07 drains before a stop) Benchmark systemd (src-systemd-service.md); SOTA src-pg-error-handling.md; check C-SRV-23.
  - Does not: does not do what J-SRV-07 does (stop the server without cutting off work in flight)


- **J-SRV-24 know the server recovered safely before I trust it again**
  - Actor: operator after an unclean stop or power loss. Trigger: the process was killed or the machine crashed.
  - Kind: new (database); no product does it. Action: report.
  - Serves: minimise the chance of corrupting a data directory - measure crash cases with recovery reported and the checkpoint named (target 3 of 3).
  - Acceptance: the server starts, recovery is reported (whether it ran, the last checkpoint, the outcome), and a query answers
  - Technical: a recovery verdict read from the log and the server state, not a raw log dump (distinct from J-SRV-20 - 24 reports recovery after a crash, 20 repairs a partial init) Benchmark pg_ctl (src-pg-ctl.md); SOTA src-paper-crashconsistency.md; check C-SRV-24.
  - Does not: does not repair corruption; it reports what recovery did


- **J-SRV-25 keep the server log from filling the disk, without losing the window I need for diagnosis**
  - Actor: operator of a long-running local server. Trigger: the log grows without bound.
  - Kind: improve (database); exists today (documented, not yet checked). Action: recommend.
  - Serves: know the disk budget before it fills - measure days of log retained; segments pruned (measured).
  - Acceptance: rotation and retention are configured, old segments are pruned, and the last N days are readable
  - Technical: a retention policy enforced by the wrapper (it rotates and prunes), with the readable window stated (distinct from J-DAT-16 - 25 bounds the log's disk use, 16 ranks what the log says) Benchmark logrotate (src-man-logrotate.md); SOTA src-pg-logging.md; check C-SRV-25.
  - Does not: does not do what J-DAT-16 does (turn the slow-query log into a ranked list of what to fix)


- **J-SRV-26 open a database read-only so nothing I type can change it**
  - Actor: developer exploring an untrusted database copy. Trigger: a dump from somewhere else must be inspected.
  - Kind: gap (database); a competitor does it, we do not. Action: act.
  - Serves: configure access safely - measure writes rejected (target 100%); selects succeeding (target 100%).
  - Acceptance: the session rejects writes with the server's own error, while selects work
  - Technical: the mode is enforced at start (default_transaction_read_only) and reported by the server, not a client-side convention (distinct from J-SRV-08 - 26 enforces read-only exploration, 08 audits authentication) Benchmark PostgreSQL 18.6 (src-pg-config-setting.md); SOTA src-pg-config-setting.md; check C-SRV-26.
  - Does not: does not do what J-SRV-08 does (know my authentication setup is unsafe before someone else connects)


- **J-SRV-27 create a role, set its password and let it connect**
  - Actor: administrator. Trigger: access must be restricted to a role.
  - Kind: improve (database); exists today (documented, not yet checked). Action: act.
  - Serves: configure access safely - measure role connections succeeding (target 1); password set and usable (target 1).
  - Acceptance: the role exists, a password is set, and a real connection as that role succeeds
  - Technical: the wrapper sets the password and proves the connection as that role, so the hba line is verified by trying it Benchmark PostgreSQL 18.6 (src-pg-auth-password.md); SOTA n/a; check C-SRV-27.
  - Does not: does not manage a directory service or external IdP (local roles only)


- **J-SRV-28 get a connection string that is correct for my driver, not just for psql**
  - Actor: developer wiring a driver or ORM. Trigger: the app connects with psycopg, SQLAlchemy or libpq.
  - Kind: new (database); no product does it. Action: report.
  - Serves: minimise time to a ready server - measure driver forms exercised by the real driver (target 5 of 5).
  - Acceptance: the DSN/URI for each supported driver form is produced and actually used by that driver in a test
  - Technical: every generated form is exercised by the real driver, not only by a string comparison (distinct from J-SRV-16 - 28 builds driver-correct connection strings, 16 isolates the socket those strings reach) Benchmark SQLAlchemy (src-sqlalchemy-engine.md); SOTA src-sqlalchemy-engine.md; check C-SRV-28.
  - Does not: does not do what J-SRV-16 does (keep each server's sockets apart and clean up the ones nobody owns)


- **J-SRV-29 start the server when the default runtime directory is not writable**
  - Actor: developer without root on a shared machine. Trigger: an unprivileged user on a locked-down host.
  - Kind: improve (database); exists today (documented, not yet checked). Action: act.
  - Serves: minimise time to a ready server - measure unprivileged starts when the default runtime dir is unwritable (target 1); directory reason reported (target 1).
  - Acceptance: a private runtime dir is chosen (or XDG_RUNTIME_DIR honoured), the server starts, and the reason for the directory choice is reported
  - Technical: the directory choice is reported, and a read-only default degrades to a temp dir instead of failing (distinct from J-SRV-03 - 03 explains a failure after it happens, 29 prevents the runtime-dir failure) Benchmark pgserver (src-issues-pgserver.md); SOTA src-issues-pgserver.md; check C-SRV-29.
  - Does not: does not do what J-SRV-03 does (know why the server did not start, from the error, without reading logs)


- **J-SRV-30 choose the port, or let one be chosen, without collisions**
  - Actor: developer running several servers. Trigger: two servers need TCP at once.
  - Kind: improve (database); exists today (documented, not yet checked). Action: act.
  - Serves: minimise time to a ready server - measure port collisions (target 0); URI port equals the chosen port.
  - Acceptance: a free port is chosen (or the requested one used), reported in the URI, and a collision is explained
  - Technical: the collision explanation names the process holding the port, not just "address in use" (distinct from J-SRV-18 - 30 chooses a free port before start, 18 diagnoses a port already taken) Benchmark pgserver (src-issues-pgserver.md); SOTA n/a; check C-SRV-30.
  - Does not: does not do what J-SRV-18 does (find out which lock, pid or port is blocking me and what to do)


- **J-SRV-31 know before initdb whether this machine can run the server**
  - Actor: developer on a fresh machine. Trigger: the first get_server on a new host.
  - Kind: improve (database); exists today (documented, not yet checked). Action: report.
  - Serves: minimise time to a ready server - measure preflight items checked (target 5); failing items named (target 100%).
  - Acceptance: one report covers permissions, disk space, shared memory, port and executable bit, and names each failing item
  - Technical: one aggregated report instead of per-error discovery, so a fix cycle is one round (distinct from J-SRV-03 - 31 checks the environment before initdb, 03 explains a failure after it) Benchmark initdb (src-pg-initdb.md); SOTA src-pg-initdb.md; check C-SRV-31.
  - Does not: does not do what J-SRV-03 does (know why the server did not start, from the error, without reading logs)


- **J-SRV-32 be sure no password appears in an error message or log line**
  - Actor: operator sharing logs and error reports. Trigger: a connection fails with a password set.
  - Kind: improve (database); exists today (documented, not yet checked). Action: report.
  - Serves: configure access safely - measure credential-shaped strings in error and log for a hostile password (target 0).
  - Acceptance: a scan of the error and the server log finds no credential-shaped value, including the DSN
  - Technical: a test with a hostile password that asserts its absence everywhere it could surface (distinct from J-SRV-08 - 32 keeps secrets out of output, 08 audits who may connect) Benchmark PostgreSQL 18.6 (src-pg-logging.md); SOTA src-pg-logging.md; check C-SRV-32.
  - Does not: does not do what J-SRV-08 does (know my authentication setup is unsafe before someone else connects)


- **J-SRV-33 run on the Python versions my app supports**
  - Actor: developer on a newer Python. Trigger: a new Python (3.13) is the app's interpreter.
  - Kind: improve (database); exists today (documented, not yet checked). Action: report.
  - Serves: minimise time to a ready server - measure suite pass rate on the newest supported Python (target 100%).
  - Acceptance: the suite passes on the newest supported Python, and requires-python states the range honestly
  - Technical: the CI matrix covers the newest Python, and pyproject's range matches what is tested Benchmark pgserver (src-issues-pgserver.md); SOTA n/a; check C-SRV-33.
  - Does not: does not pin a Python version; it declares the range it tests


- **J-SRV-34 start the server on my platform (macOS Intel, Windows), or get a clear unsupported-platform error**
  - Actor: developer on macOS 14 Intel. Trigger: initdb fails on start.
  - Kind: improve (database); exists today (documented, not yet checked). Action: report.
  - Serves: know why a start failed and what to do - measure platforms classified start or unsupported with the triple named (target 100%).
  - Acceptance: either the server starts, or the error names the platform triple and the supported ones
  - Technical: the platform is checked before initdb, so the error is a platform statement, not a raw command dump Benchmark pgserver (src-issues-pgserver.md); SOTA n/a; check C-SRV-34.
  - Does not: does not emulate a platform it cannot run on


- **J-SRV-36 get UTF-8 for a new database by default instead of the platform encoding**
  - Actor: developer creating a database. Trigger: a database is created on Windows.
  - Kind: improve (database); exists today (documented, not yet checked). Action: act.
  - Serves: get correct rows and types back - measure new databases created UTF-8 by default (target 100%); non-ASCII round-trip passes.
  - Acceptance: a new database is UTF-8 unless the caller asks otherwise, and the choice is reported
  - Technical: the encoding is explicit in the create call and tested with non-ASCII data Benchmark pgserver (src-issues-pgserver.md); SOTA n/a; check C-SRV-36.
  - Does not: does not change the encoding of existing databases


- **J-SRV-37 start a server in milliseconds by cloning a pre-initialised cluster**
  - Actor: developer starting many servers. Trigger: repeated starts in a test suite.
  - Kind: improve (database); exists today (documented, not yet checked). Action: act.
  - Serves: minimise time to a ready server - measure warm start p95 in ms versus cold initdb in s (target: at least 5x faster).
  - Acceptance: a cached cluster template is initialised once, cloned per start, and the clone is independent (a write does not leak)
  - Technical: the template is checksum-verified before reuse and invalidated when the binaries change (distinct from J-SRV-01 - 37 clones a pre-initialised cluster, 01 starts from scratch) (pytest-postgresql clones a database inside one cluster; this clones an entire pre-initialised cluster) Benchmark pytest-postgresql (src-pytest-postgresql-pypi.md); SOTA src-pg-templatedbs.md; check C-SRV-37.
  - Does not: does not do what J-SRV-01 does (run a real PostgreSQL with no server install and no container runtime)


- **J-SRV-39 get a stable default locale so sort order cannot change under me**
  - Actor: developer relying on text ordering. Trigger: a cluster is created.
  - Kind: improve (database); exists today (documented, not yet checked). Action: recommend.
  - Serves: minimise the chance of corrupting a data directory - measure the locale actually in force is printed and recorded; a libc change is detectable.
  - Acceptance: the default is a documented stable locale (builtin C.UTF-8), stated in the start report; an inherited LANG is reported as an override the caller chose
  - Technical: the locale actually in force is printed and recorded with the cluster, so a later glibc change is detectable (distinct from J-SRV-09 - 39 chooses and records the default locale, 09 detects a change that would invalidate indexes) Benchmark PostgreSQL 18.6 (src-pg-initdb.md); SOTA src-pg-locale.md; check C-SRV-39.
  - Does not: does not do what J-SRV-09 does (know whether a locale or collation change will silently invalidate my text indexes)


- **J-SRV-40 end the session that blocks everyone else, after seeing who it is**
  - Actor: developer with a stuck query. Trigger: a lock wait will not clear.
  - Kind: gap (database); a competitor does it, we do not. Action: recommend.
  - Serves: find the blocking query - measure blocker resolved by wait graph (target 100%); sessions terminated without confirmation (target 0).
  - Acceptance: the blocker's pid, user, SQL and age are shown; after confirmation the session ends and the waiting query proceeds or fails
  - Technical: the pid is resolved by the wait graph automatically, and the kill is a recommend-then-confirm action with an audit record (in pg_activity the operator selects the backend) (distinct from J-SRV-12 - 12 diagnoses the blocker, 40 ends it after confirmation) Benchmark pg_activity (src-tool-pgactivity.md); SOTA src-pg-locks-view.md; check C-SRV-40.
  - Does not: does not do what J-SRV-12 does (find which query is blocking which, and who holds the lock)


- **J-SRV-41 get line editing and history in the bundled psql**
  - Actor: developer using psql interactively. Trigger: an interactive psql session.
  - Kind: improve (database); exists today (documented, not yet checked). Action: report.
  - Serves: work comfortably in the client - measure interactive psql has line editing and history (target 1), or its absence is stated.
  - Acceptance: arrow keys edit, history persists across sessions, or the wheel states plainly that line editing is not included
  - Technical: the build flag and the test agree - either readline is enabled or the absence is asserted with a reason Benchmark psql from a system PostgreSQL (src-pg-app-psql.md); SOTA src-pg-app-psql.md; check C-SRV-41.
  - Does not: does not change what the bundled psql can do beyond making the build and the test agree (line editing enabled, or its absence asserted)


- **J-SRV-42 review what destructive actions the wrapper has taken**
  - Actor: operator after something was deleted. Trigger: a data directory or backup disappeared.
  - Kind: new (database); no product does it. Action: report.
  - Serves: minimise the chance of corrupting a data directory - measure destructive actions present in the trail / actions taken (target 100%).
  - Acceptance: a chronological trail lists every destructive action with time, actor, command, confirmation and before/after summary
  - Technical: one trail over the wrapper's actions (not the server's SQL), readable without the log format (distinct from J-SRV-32 - 42 reviews what happened, 32 prevents a secret from being written) Benchmark PostgreSQL 18.6 (src-pg-logging.md); SOTA src-pg-logging.md; check C-SRV-42.
  - Does not: does not do what J-SRV-32 does (be sure no password appears in an error message or log line)


- **J-SRV-43 refuse to start a data directory that is not the one I think**
  - Actor: developer with several data directories. Trigger: a stale path or a copied directory.
  - Kind: new (database); no product does it. Action: report.
  - Serves: minimise the chance of corrupting a data directory - measure wrong-directory starts refused (target 100%).
  - Acceptance: an identity tag written at init is checked on start, and a mismatch is refused with both identities named
  - Technical: the tag survives copies and is not the path (so a moved cluster still starts) (distinct from J-SRV-20 - 43 refuses the wrong cluster, 20 repairs a half-initialised one) (the identity tag itself is this run's design) Benchmark pg_ctl (src-pg-ctl.md); SOTA src-pg-controldata.md; check C-SRV-43.
  - Does not: does not do what J-SRV-20 does (recover from a half-initialised data directory instead of a confusing failure)


- **J-SRV-44 stop a restart loop from hammering the machine**
  - Actor: operator of a server that keeps dying. Trigger: the postmaster dies repeatedly.
  - Kind: improve (database); exists today (documented, not yet checked). Action: act.
  - Serves: keep running without a babysitter - measure restarts in a loop before giving up (bounded); give-up reported (target 1).
  - Acceptance: restarts are rate-limited with backoff, and the loop is reported with the last error instead of retrying forever
  - Technical: the backoff and the giving-up decision live inside the supervisor, with the last error reported (distinct from J-SRV-23 - 44 stops a failing loop, 23 keeps a healthy server running) Benchmark systemd (src-systemd-service.md); SOTA src-systemd-service.md; check C-SRV-44.
  - Does not: does not do what J-SRV-23 does (keep the server supervised even when my Python process exits)


- **J-SRV-45 ask the database a question in my own words and get SQL I can see and run read-only**
  - Actor: developer who knows the question, not the SQL. Trigger: I do not remember the schema or the SQL.
  - Kind: gap (database); a competitor does it, we do not. Action: recommend.
  - Serves: get correct rows and types back - measure generated SQL shown before execution (target 100%); writes attempted under the read-only guard (target 0).
  - Acceptance: a question becomes SQL with the schema grounded, the SQL is shown, and it runs read-only with the rows
  - Technical: the generated SQL is shown before it runs and executed under a read-only transaction, with the schema it used (distinct from J-DAT-01 - 45 turns a question into SQL, 1 runs SQL the user wrote) Benchmark Vanna (src-tool-vanna.md); SOTA src-paper-xiyansql.md; check C-SRV-45.
  - Does not: does not do what J-DAT-01 does (run SQL and get rows back with the right types)


- **J-SRV-46 archive WAL somewhere other than the same disk**
  - Actor: operator with off-machine storage. Trigger: durability matters beyond this machine.
  - Kind: new (database); no product does it. Action: recommend.
  - Serves: prove a backup restores - measure remote restore answers (target 1); archive continuity gaps (target 0).
  - Acceptance: archive_command writes to the configured remote path, a restore from it works, and continuity is checked
  - Technical: the remote destination is verified with a drill, not only by exit codes Benchmark pgBackRest (src-tool-pgbackrest.md); SOTA src-pg-pitr.md; check C-SRV-46.
  - Does not: Not an OS service manager: systemd, compose or Kubernetes own the machine-level process.


- **J-DAT-01 run SQL and get rows back with the right types**
  - Actor: developer running SQL. Trigger: a query is needed.
  - Kind: improve (database); exists today (documented, not yet checked). Action: act.
  - Serves: get correct rows and types back - measure rows returned as dicts (target 100%); tracebacks for unsupported types (target 0).
  - Acceptance: rows come back as dicts; a type without a JSON cast fails with a named error, never a traceback
  - Technical: rows() returns structured dicts via json_agg, with a typed fallback for types JSON cannot carry (distinct from J-DAT-05 - 01 is the ordinary row path, 05 is the typed fallback for unsupported column types) Benchmark psycopg 3 (src-psycopg-adapt.md); SOTA n/a; check C-DAT-01.
  - Does not: does not do what J-DAT-05 does (read results whose column types have no JSON cast)


- **J-DAT-02 dump and restore a database without surprises**
  - Actor: developer moving data. Trigger: seeding, exporting or recovering.
  - Kind: improve (database); exists today (documented, not yet checked). Action: recommend.
  - Serves: move data in and out safely - measure restored row counts equal to source (target 100% of tables).
  - Acceptance: a dump restores into a fresh database and the row counts match
  - Technical: the wrapper pairs the right format with the right parallelism and verifies the restored row counts (distinct from J-DAT-07 - 02 is the general dump/restore, 07 parallelizes it and 19 verifies it) Benchmark pg_dump (src-pg-dump.md); SOTA n/a; check C-DAT-02.
  - Does not: does not do what J-DAT-07 does (dump and restore in parallel)


- **J-DAT-03 take a backup I can prove restores**
  - Actor: operator. Trigger: before a risky change.
  - Kind: improve (database); exists today (documented, not yet checked). Action: recommend.
  - Serves: prove a backup restores - measure verification pass rate (target 100%); consistency query answers after restore (target 1).
  - Acceptance: the backup verifies and a restored server answers a consistency query
  - Technical: the wrapper runs the restore drill, not only the manifest check Benchmark pgBackRest (src-tool-pgbackrest.md); SOTA n/a; check C-DAT-03.
  - Does not: does not repair a bad backup, nor keep the restored cluster


- **J-DAT-04 restore to a point in time on Windows**
  - Actor: operator on Windows. Trigger: a bad change happened on a Windows install.
  - Kind: gap (database); a competitor does it, we do not. Action: recommend.
  - Serves: recover to a point in time - measure Windows coverage: executed or an unexecuted entry naming the harness (target: no silent claim).
  - Acceptance: archive_to and restore_to_point work on Windows, or the limitation is stated where the user reads it
  - Technical: the wrapper's POSIX-only commands are replaced by cross-platform equivalents Benchmark PostgreSQL 18.6 on Windows (src-pg-pitr.md); SOTA n/a; check C-DAT-04.
  - Does not: does not add TLS or a Windows service wrapper


- **J-DAT-05 read results whose column types have no JSON cast**
  - Actor: developer querying AGE or another typed extension. Trigger: a query returns agtype or a custom type.
  - Kind: gap (database); a competitor does it, we do not. Action: report.
  - Serves: get correct rows and types back - measure typed fallbacks succeeding / unsupported types encountered; named errors (target 100%).
  - Acceptance: the value comes back typed (text or binary decoded), or a named UnsupportedTypeError says which type and what to use instead
  - Technical: a typed fallback path chosen from the cursor description, not a global switch (distinct from J-DAT-23 - 05 reads result types, 23 writes an export format) Benchmark psycopg 3 (src-psycopg-adapt.md); SOTA src-pg-copy.md; check C-DAT-05.
  - Does not: does not do what J-DAT-23 does (export a query to CSV so a spreadsheet or pandas reads it unchanged)


- **J-DAT-06 stream a huge result without holding it in memory**
  - Actor: developer exporting a large table. Trigger: the result is larger than RAM.
  - Kind: gap (database); a competitor does it, we do not. Action: act.
  - Serves: get correct rows and types back - measure peak RSS while streaming M rows (target flat within 10%).
  - Acceptance: rows arrive in bounded chunks and memory stays flat
  - Technical: a chunked iterator on the Server API with the cursor closed on error (distinct from J-DAT-05 - 06 streams a large result, 05 types a result) Benchmark psycopg 3 (src-psycopg-cursors.md); SOTA src-pg-declare.md; check C-DAT-06.
  - Does not: does not do what J-DAT-05 does (read results whose column types have no JSON cast)


- **J-DAT-07 dump and restore in parallel**
  - Actor: developer taking a dump of a big database. Trigger: a dump takes minutes.
  - Kind: improve (database); exists today (documented, not yet checked). Action: recommend.
  - Serves: move data in and out safely - measure wall time at -j N versus -j 1 (speedup measured); restore correctness after parallel restore.
  - Acceptance: the dump runs with N jobs in directory format and restores with N jobs
  - Technical: format and job flags chosen together (parallel dump requires directory format), refusing impossible combinations (distinct from J-DAT-19 - 07 moves data fast, 19 proves the move was exact) Benchmark pg_dump (src-pg-dump.md); SOTA src-pg-dump.md; check C-DAT-07.
  - Does not: does not do what J-DAT-19 does (know a migration moved all the data and exactly the data)


- **J-DAT-08 restore only the objects I choose**
  - Actor: developer restoring into a live database. Trigger: a partial recovery is needed.
  - Kind: gap (database); a competitor does it, we do not. Action: recommend.
  - Serves: move data in and out safely - measure objects created equal to the list file (target exact); extra objects (target 0).
  - Acceptance: a list file selects objects, and the restore creates exactly them
  - Technical: a generated list file from table names, with the exact-object assertion (distinct from J-DAT-19 - 08 restores a chosen subset, 19 verifies the whole) Benchmark pg_restore (src-pg-restore.md); SOTA src-pg-restore.md; check C-DAT-08.
  - Does not: does not do what J-DAT-19 does (know a migration moved all the data and exactly the data)


- **J-DAT-09 prove the data files are checksum-clean before trusting them**
  - Actor: operator after an unclean shutdown. Trigger: a crash or a hardware suspicion.
  - Kind: improve (database); exists today (documented, not yet checked). Action: report.
  - Serves: minimise the chance of corrupting a data directory - measure checksum verdict ok or bad blocks named (target: ok); run time on 100 MB.
  - Acceptance: a checksum verification over the stopped cluster reports ok or the bad blocks
  - Technical: the check is exposed as a lifecycle step (stop, verify, restart) with the result recorded (distinct from J-DAT-10 - 09 checks page checksums offline, 10 checks index and heap consistency online) Benchmark pg_checksums (src-pg-checksums.md); SOTA src-pg-checksums.md; check C-DAT-09.
  - Does not: does not do what J-DAT-10 does (verify index and heap consistency while the server runs)


- **J-DAT-10 verify index and heap consistency while the server runs**
  - Actor: operator suspecting index corruption. Trigger: a query returns wrong rows or a crash happened.
  - Kind: improve (database); exists today (documented, not yet checked). Action: report.
  - Serves: minimise the chance of corrupting a data directory - measure relations checked and verdict per relation; false negatives (target 0).
  - Acceptance: amcheck reports ok or names the failing relation and block
  - Technical: a structured verdict per relation, not a boolean, and no rebuild before the verdict Benchmark amcheck (src-pg-amcheck.md); SOTA src-pg-amcheck.md; check C-DAT-10.
  - Does not: does not repair a corrupt index (it reports)


- **J-DAT-11 retry a serialization failure correctly instead of crashing**
  - Actor: developer using serializable isolation. Trigger: the server aborts a transaction with a serialization failure.
  - Kind: new (database); no product does it. Action: recommend.
  - Serves: get correct rows and types back - measure retries before success <= bound; non-serialization errors retried (target 0).
  - Acceptance: the transaction is retried with backoff up to a bound, and the final outcome is reported
  - Technical: retries only the documented serialization SQLSTATE, never general errors, with a bounded attempt count (distinct from J-DAT-24 - 11 retries a serialization failure, 24 rolls back part of one transaction) Benchmark psycopg 3 (src-psycopg-transactions.md); SOTA src-pg-transaction-iso.md; check C-DAT-11.
  - Does not: does not do what J-DAT-24 does (nest transactions safely)


- **J-DAT-12 take a named lock that my database releases for me**
  - Actor: developer coordinating two processes. Trigger: two workers must not run a job twice.
  - Kind: gap (database); a competitor does it, we do not. Action: act.
  - Serves: coordinate concurrent work - measure locks released at exit (target 100%); leaked locks after a crash (measured).
  - Acceptance: a named advisory lock is held for the transaction or session and released on exit
  - Technical: context-manager scoping with the key namespace documented, and the lock level (shared/exclusive, session/transaction) chosen explicitly (distinct from J-DAT-13 - 12 takes a named lock, 13 filters rows by role) Benchmark PostgreSQL 18.6 (src-pg-advisory-lock.md); SOTA src-pg-advisory-lock.md; check C-DAT-12.
  - Does not: does not do what J-DAT-13 does (restrict rows by role without hand-writing every WHERE clause)


- **J-DAT-13 restrict rows by role without hand-writing every WHERE clause**
  - Actor: developer building multi-user data access. Trigger: more than one principal reads a table.
  - Kind: gap (database); a competitor does it, we do not. Action: recommend.
  - Serves: configure access safely - measure policy verbs covered (target 4 of 4); rows visible per role matrix (target exact).
  - Acceptance: RLS is enabled with policies for select/insert/update/delete and a test per role proves the filter
  - Technical: a helper that enables RLS and creates a policy per verb, with a matrix test showing each role sees exactly its rows (distinct from J-DAT-12 - 13 filters rows by role, 12 coordinates two processes) Benchmark PostgreSQL row security (src-pg-rls.md); SOTA src-pg-rls.md; check C-DAT-13.
  - Does not: does not do what J-DAT-12 does (take a named lock that my database releases for me)


- **J-DAT-14 know which tables are bloating and what to do**
  - Actor: operator. Trigger: disk usage grows without data growth.
  - Kind: new (database); no product does it. Action: act.
  - Serves: know the disk budget before it fills - measure tables ranked with a recommended action; wraparound age margin in millions of XIDs.
  - Acceptance: a report lists dead tuples, last autovacuum, wraparound risk and the recommended action per table, and can run the action on request
  - Technical: ranks by cost-recovery, names the action (vacuum, analyze, reindex) and explains it (distinct from J-DAT-29 - 14 ranks bloat, 29 finds the transaction blocking its reclamation), and can run the recommended action on request (pg_repack-style) Benchmark pg_repack (src-tool-pgrepack.md); SOTA src-pg-vacuum.md; check C-DAT-14.
  - Does not: does not do what J-DAT-29 does (find the transaction that blocks vacuum and space reclamation)


- **J-DAT-15 catch a query plan regression before it hurts**
  - Actor: developer after a wheel upgrade. Trigger: a new version or a new index.
  - Kind: new (database); no product does it. Action: act.
  - Serves: keep performance from regressing - measure plan changes reported with both plans (target: every changed query); estimate error factor.
  - Acceptance: plans for a saved query set are captured before and after, and a changed plan is reported with both plans
  - Technical: a stored plan fingerprint per query, diffed across versions, with the row-estimate error named (distinct from J-DAT-16 - 15 compares query plans across versions, 16 ranks statements from the log) Benchmark pgMustard (src-tool-pgmustard.md); SOTA src-pg-explain.md; check C-DAT-15.
  - Does not: does not do what J-DAT-16 does (turn the slow-query log into a ranked list of what to fix)


- **J-DAT-16 turn the slow-query log into a ranked list of what to fix**
  - Actor: developer tuning a slow app. Trigger: log_min_duration_statement has collected entries.
  - Kind: gap (database); a competitor does it, we do not. Action: act.
  - Serves: keep performance from regressing - measure statements grouped; share of total time in the top 10 (reported, target: top 10 <= 80% of time).
  - Acceptance: a report ranks statements by total time, groups them by normalized form, and names the worst
  - Technical: parses the actual log format the server emits, normalizes parameters, and separates count from duration (distinct from J-DAT-15 - 16 ranks log statements, 15 detects a plan regression) Benchmark pgBadger (src-tool-pgbadger.md); SOTA src-pg-logging.md; check C-DAT-16.
  - Does not: does not do what J-DAT-15 does (catch a query plan regression before it hurts)


- **J-DAT-17 manage replication slots so WAL does not grow without bound**
  - Actor: operator with logical consumers. Trigger: a logical consumer exists.
  - Kind: new (database); no product does it. Action: recommend.
  - Serves: know the disk budget before it fills - measure retained WAL bytes per slot; abandoned slots dropped after confirmation (target 1).
  - Acceptance: a report lists slots with retained WAL, lag and active state, and can drop an abandoned slot after confirming it
  - Technical: names the slot responsible for retained WAL before the disk fills, with the safe-drop confirmation (distinct from J-DAT-25 - this job manages slot retention; J-DAT-25 consumes the change stream) Benchmark PostgreSQL 18.6 (src-pg-logical-decoding.md); SOTA src-pg-replication-slots-view.md; check C-DAT-17.
  - Does not: does not do what J-DAT-25 does (consume database changes as a stream instead of polling)


- **J-DAT-18 keep the database small by dropping old data cheaply**
  - Actor: operator with growing time-series data. Trigger: data older than a retention window exists.
  - Kind: gap (database); a competitor does it, we do not. Action: recommend.
  - Serves: know the disk budget before it fills - measure space freed in MB after dropping a partition; dead tuples left (target 0).
  - Acceptance: old partitions are dropped in one statement and the space is really freed
  - Technical: a retention helper that requires a partitioned table and refuses a plain DELETE path, with space measured after (distinct from J-DAT-21 - 18 drops old table partitions, 21 deletes old backups) Benchmark pg_partman (src-tool-pgpartman.md); SOTA src-pg-partitioning.md; check C-DAT-18.
  - Does not: does not do what J-DAT-21 does (keep only the useful backups without breaking the chains that still restore)


- **J-DAT-19 know a migration moved all the data and exactly the data**
  - Actor: developer migrating between environments. Trigger: a dump loaded into a new database.
  - Kind: new (database); no product does it. Action: report.
  - Serves: move data in and out safely - measure tables with matching count and checksum (target 100%); mismatches named (target 0).
  - Acceptance: per-table row counts and checksums match the source, and a mismatch names the table
  - Technical: a full comparison (count plus per-table checksum) that names every differing table, not a spot check (distinct from J-DAT-08 - 19 verifies a whole restore, 8 restores a subset) Benchmark pg_dump (src-pg-dump.md); SOTA src-pg-dump.md; check C-DAT-19.
  - Does not: does not do what J-DAT-08 does (restore only the objects I choose)


- **J-DAT-20 load a CSV with the right column types without hand-writing a schema**
  - Actor: developer importing a CSV. Trigger: a CSV must become a table.
  - Kind: gap (database); a competitor does it, we do not. Action: act.
  - Serves: move data in and out safely - measure columns inferred correctly on a sample set (target 100%); load errors (target 0).
  - Acceptance: a CREATE TABLE with inferred types and a COPY that loads it, with a preview before the load
  - Technical: inference limited to a closed type set with a preview and a refusal to coerce ambiguous columns silently (distinct from J-DAT-23 - 20 imports a CSV, 23 exports one) Benchmark pgloader (src-tool-pgloader.md); SOTA src-pg-copy.md; check C-DAT-20.
  - Does not: does not do what J-DAT-23 does (export a query to CSV so a spreadsheet or pandas reads it unchanged)


- **J-DAT-21 keep only the useful backups without breaking the chains that still restore**
  - Actor: operator with a backup history. Trigger: the archive grows.
  - Kind: gap (database); a competitor does it, we do not. Action: recommend.
  - Serves: prove a backup restores - measure retained chains that still restore (target 100%); bytes deleted.
  - Acceptance: old backups beyond a policy are removed only when no retained incremental depends on them
  - Technical: dependency-aware retention over the chain, refusing to delete an anchor that a kept incremental needs (distinct from J-DAT-27 - 21 deletes backups safely, 27 checks the archive is continuous) Benchmark pgBackRest (src-tool-pgbackrest.md); SOTA src-pg-basebackup.md; check C-DAT-21.
  - Does not: does not do what J-DAT-27 does (know my archive_command cannot corrupt the archive before I rely on it)


- **J-DAT-22 clone a database quickly for an experiment or a test**
  - Actor: developer needing a disposable copy of a database. Trigger: two states must coexist.
  - Kind: improve (database); exists today (documented, not yet checked). Action: act.
  - Serves: move data in and out safely - measure writes to the copy visible in the original (target 0); clone time in seconds.
  - Acceptance: an independent copy exists and changes to it do not touch the original
  - Technical: the copy path is chosen by size (template clone when idle, dump/restore otherwise) and the isolation is tested (distinct from J-DAT-26 - 22 is a disposable clone, 26 is a continuously updated standby) Benchmark PostgreSQL 18.6 (src-pg-templatedbs.md); SOTA src-pg-templatedbs.md; check C-DAT-22.
  - Does not: does not do what J-DAT-26 does (run a warm standby of my local database for read queries)


- **J-DAT-23 export a query to CSV so a spreadsheet or pandas reads it unchanged**
  - Actor: developer exporting for analysis. Trigger: analysis moves to another tool.
  - Kind: improve (database); exists today (documented, not yet checked). Action: act.
  - Serves: move data in and out safely - measure NULL versus empty string distinguishable (target 100%); round-trip rows equal.
  - Acceptance: a CSV file with a header, correct quoting, and NULLs distinguishable from empty strings
  - Technical: NULL versus empty-string kept distinct in the output, which a naive CSV export loses Benchmark PostgreSQL 18.6 (src-pg-copy.md); SOTA src-pg-copy.md; check C-DAT-23.
  - Does not: does not export other formats (Parquet, JSON) in this job


- **J-DAT-24 nest transactions safely**
  - Actor: developer using a savepoint-heavy workflow. Trigger: part of a transaction may fail without aborting all of it.
  - Kind: gap (database); a competitor does it, we do not. Action: act.
  - Serves: test my app against database failures - measure inner rollback leaves the outer commit (target 1); rows after rollback equal the savepoint state.
  - Acceptance: a savepoint rolls back the inner part and the outer transaction commits
  - Technical: a context manager that emits SAVEPOINT / ROLLBACK TO / RELEASE and keeps the outer transaction alive (distinct from J-DAT-11 - 24 nests inside a transaction, 11 retries a whole one) Benchmark psycopg 3 (src-psycopg-transactions.md); SOTA src-pg-savepoint.md; check C-DAT-24.
  - Does not: does not do what J-DAT-11 does (retry a serialization failure correctly instead of crashing)


- **J-DAT-25 consume database changes as a stream instead of polling**
  - Actor: developer feeding another system from the database. Trigger: another service must react to rows changing.
  - Kind: gap (database); a competitor does it, we do not. Action: recommend.
  - Serves: move data in and out safely - measure changes streamed and acknowledged; retained WAL bounded (target: no growth across idle periods).
  - Acceptance: a logical slot streams inserts/updates/deletes, the consumer acknowledges them, and the slot's retained WAL stays bounded
  - Technical: acknowledgement and retained-WAL accounting are visible, so an abandoned consumer cannot fill the disk silently (distinct from J-DAT-17 - 25 consumes changes, 17 accounts for their retention) Benchmark Debezium (src-tool-debezium.md); SOTA src-pg-logical-decoding.md; check C-DAT-25.
  - Does not: does not do what J-DAT-17 does (manage replication slots so WAL does not grow without bound)


- **J-DAT-26 run a warm standby of my local database for read queries**
  - Actor: developer needing a read-only copy that keeps up. Trigger: readers should not compete with writers.
  - Kind: gap (database); a competitor does it, we do not. Action: act.
  - Serves: move data in and out safely - measure lag in bytes/seconds while serving reads; query answers (target 1).
  - Acceptance: a standby from a base backup streams WAL, stays current, and serves read-only queries
  - Technical: the standby is managed through the same lifecycle (start, stop, catch-up reported) (distinct from J-DAT-22 - 26 keeps a standby current, 22 clones once) Benchmark PostgreSQL 18.6 (src-pg-pitr.md); SOTA src-pg-pitr.md; check C-DAT-26.
  - Does not: does not do what J-DAT-22 does (clone a database quickly for an experiment or a test)


- **J-DAT-27 know my archive_command cannot corrupt the archive before I rely on it**
  - Actor: operator configuring archiving. Trigger: archive_to is configured.
  - Kind: gap (database); a competitor does it, we do not. Action: report.
  - Serves: prove a backup restores - measure unsafe archive commands refused (target 2 of 2 simulated: overwrite, always-zero).
  - Acceptance: the command is checked for overwrite refusal and for a nonzero exit on failure, and a test simulates both
  - Technical: a behavioural test (it runs the command against an existing file and a failing copy) rather than a string check (distinct from J-DAT-28 - 27 checks the archive, 28 finds a recovery target in it) Benchmark pgBackRest (src-tool-pgbackrest.md); SOTA src-pg-pitr.md; check C-DAT-27.
  - Does not: does not do what J-DAT-28 does (find the exact recovery target (time or LSN) just before the bad change)


- **J-DAT-28 find the exact recovery target (time or LSN) just before the bad change**
  - Actor: operator recovering from a mistake. Trigger: someone dropped a table an hour ago.
  - Kind: new (database); no product does it. Action: report.
  - Serves: recover to a point in time - measure candidate targets around the bad transaction (reported); restore to the chosen one (target 1).
  - Acceptance: candidate targets are shown from WAL/archive contents with what happened around them, and one can be chosen for restore
  - Technical: the target is derived from what the WAL actually contains, not from the operator's memory (distinct from J-DAT-27 - 28 finds a target, 27 proves the archive is whole) Benchmark pgBackRest (src-tool-pgbackrest.md); SOTA src-pg-pitr.md; check C-DAT-28.
  - Does not: does not restore - it only finds the target


- **J-DAT-29 find the transaction that blocks vacuum and space reclamation**
  - Actor: operator whose disk will not shrink. Trigger: dead tuples do not go away.
  - Kind: new (database); no product does it. Action: report.
  - Serves: know the disk budget before it fills - measure xmin holders named (target 100%); blocking age in seconds.
  - Acceptance: the oldest xmin holder is named with its SQL, age and duration, and the consequence is stated
  - Technical: names the specific backend holding the xmin horizon instead of only reporting bloat (distinct from J-DAT-14 - 29 names who blocks vacuum, 14 reports what is bloated) (the horizon inference is this run's design) Benchmark PostgreSQL 18.6 (src-pg-monitoring-stats.md); SOTA src-pg-monitoring-stats.md; check C-DAT-29.
  - Does not: does not do what J-DAT-14 does (know which tables are bloating and what to do)


- **J-DAT-30 upgrade a major version with my data**
  - Actor: operator. Trigger: a new wheel ships a new major.
  - Kind: improve (database); exists today (documented, not yet checked). Action: recommend.
  - Serves: move between PostgreSQL versions safely - measure post-upgrade row counts equal to pre-upgrade (target 100%); or an unexecuted entry naming PG_OLD_BINDIR.
  - Acceptance: the upgraded cluster serves the same data (or the run records the unexecuted entry naming PG_OLD_BINDIR)
  - Technical: the wrapper locates both trees, checks the preconditions (checksums, sockets) and verifies the data after (distinct from J-TST-34 - 30 is the upgrade operation itself, 34 tests it from the previous wheel and 17 runs versions side by side) Benchmark pg_upgrade (src-pg-upgrade.md); SOTA n/a; check C-DAT-30.
  - Does not: does not do what J-TST-34 does (prove an upgrade from the previous wheel keeps a user's data and tests green)


- **J-DAT-31 move the data directory to a new path or disk**
  - Actor: operator. Trigger: the install or disk changes.
  - Kind: improve (database); exists today (documented, not yet checked). Action: recommend.
  - Serves: minimise the chance of corrupting a data directory - measure content hash before = after (target 100%); paths it cannot rewrite named (target 0 silent).
  - Acceptance: the cluster runs from the new path with identical content, or a refusal names the stored path it cannot rewrite
  - Technical: a pre-move inventory of stored absolute paths and a checked move with a content comparison, refusing when a path cannot be rewritten Benchmark PostgreSQL 18.6 (src-pg-ctl.md); SOTA n/a; check C-DAT-31.
  - Does not: does not change the cluster's version or content


- **J-DAT-32 know a point-in-time restore reached exactly the target, no more**
  - Actor: operator recovering from a mistake. Trigger: a restore to a target time or LSN completed.
  - Kind: new (database); no product does it. Action: report.
  - Serves: recover to a point in time - measure restored last commit at or before the target (target 100%); bad-change probe absent (target 1).
  - Acceptance: the restored cluster's last commit is at or before the target and a probe shows the bad change is absent
  - Technical: a before/after probe of the bad change, not only a timeline number (distinct from J-DAT-28 - 28 finds the target, 32 proves the restore reached exactly it) Benchmark pgBackRest (src-tool-pgbackrest.md); SOTA src-pg-pitr.md; check C-DAT-32.
  - Does not: does not keep the restored cluster


- **J-DAT-35 rehearse the upgrade on a copy before touching the real cluster**
  - Actor: operator planning a major upgrade. Trigger: a new wheel ships a new major.
  - Kind: gap (database); a competitor does it, we do not. Action: recommend.
  - Serves: move between PostgreSQL versions safely - measure rehearsals reporting breakage before the real upgrade (target 100%); changes to the original during a rehearsal (target 0).
  - Acceptance: a clone is upgraded, the suite runs against it, and the report lists what broke, with the original untouched
  - Technical: the rehearsal restores the original on failure and compares the data afterwards (distinct from J-DAT-30 - 35 rehearses on a clone, 30 performs the upgrade; and from J-TST-34 - 35 is the operator's rehearsal, 34 is the wheel's CI test) Benchmark pg_upgrade (src-pg-upgrade.md); SOTA src-pg-upgrade.md; check C-DAT-35.
  - Does not: does not do what J-DAT-30 does (upgrade a major version with my data)


- **J-DAT-33 know my WAL archive is continuous and readable before I need to restore**
  - Actor: operator. Trigger: archiving is enabled.
  - Kind: gap (database); a competitor does it, we do not. Action: report.
  - Serves: prove a backup restores - measure archive gaps reported (target 0 unexplained); timeline switches listed.
  - Acceptance: a check walks the archived segments, reports gaps, unreadable segments and timeline switches
  - Technical: a continuity check across timelines, which a plain file listing cannot do (distinct from J-SRV-06 - J-DAT-33 checks archived WAL for gaps, J-SRV-06 predicts WAL volume) Benchmark pgBackRest (src-tool-pgbackrest.md); SOTA src-pg-pitr.md; check C-DAT-33.
  - Does not: does not repair the archive


- **J-DAT-34 take an incremental backup and know the chain restores**
  - Actor: operator with a large database. Trigger: a full base backup exists.
  - Kind: improve (database); exists today (documented, not yet checked). Action: recommend.
  - Serves: prove a backup restores - measure combined restore answers after N incrementals (target 1 chain); restore time in seconds.
  - Acceptance: an incremental backup is taken, the chain is combined, and a restore of the combined backup answers
  - Technical: the chain is tracked and verified as a whole (summaries present, checksum state constant), not just each piece (distinct from J-SRV-21 - J-DAT-34 verifies a backup chain, J-SRV-21 replays a start command) Benchmark pgBackRest (src-tool-pgbackrest.md); SOTA src-pg-basebackup.md; check C-DAT-34.
  - Does not: does not do what J-SRV-21 does (restart a server exactly as it was last started)


### toolkit


- **J-EXT-01 know which extensions this build carries and turn one on**
  - Actor: developer. Trigger: the app needs an extension.
  - Kind: improve (toolkit); exists today (documented, not yet checked). Action: act.
  - Serves: turn on what I need and know it works - measure extensions listed (target 57); create+verify success rate (target 100% of enabled).
  - Acceptance: the extension is listed, created, and reported installed with its version
  - Technical: a full inventory of 57 extensions with versions and a create/verify pair, not one bundled extension Benchmark PostgreSQL 18.6 (src-pg-createextension.md); SOTA n/a; check C-EXT-01.
  - Does not: does not build extensions the wheel lacks


- **J-EXT-02 store embeddings and search them well**
  - Actor: developer building retrieval. Trigger: a document set must be searchable.
  - Kind: improve (toolkit); exists today (documented, not yet checked). Action: act.
  - Serves: use vectors, graphs and text - measure recall@10 vs exact search; ANN index used in the plan (target yes).
  - Acceptance: nearest neighbours come back in order and an ANN index is used
  - Technical: helpers that choose the index type, monitor the build and tune hybrid weights (distinct from J-EXT-06 - 02 is the vector store at all, 06 chooses its index and 07 watches the build) Benchmark pgvectorscale (src-tool-pgvectorscale.md); SOTA n/a; check C-EXT-02.
  - Does not: does not do what J-EXT-06 does (choose the right vector index for my data size and query pattern)


- **J-EXT-03 enable an extension whose dependencies are missing, and understand the failure**
  - Actor: developer enabling an extension with prerequisites. Trigger: CREATE EXTENSION fails on a dependency.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: act.
  - Serves: turn on what I need and know it works - measure missing prerequisites named (target 100%); final set after CASCADE reported.
  - Acceptance: the missing prerequisites are named and CASCADE resolves them, with the resulting set reported
  - Technical: a pre-flight dependency report before the attempt, and the final set listed after (distinct from J-EXT-22 - 03 resolves dependencies at creation, 22 reproduces an exact set elsewhere) Benchmark CREATE EXTENSION (src-pg-createextension.md); SOTA src-pg-createextension.md; check C-EXT-03.
  - Does not: does not do what J-EXT-22 does (recreate exactly this extension set, with versions, somewhere else)


- **J-EXT-04 upgrade every enabled extension to the new scripts and know which cannot**
  - Actor: operator after a wheel upgrade. Trigger: the wheel changed.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: recommend.
  - Serves: keep extensions working across upgrades - measure enabled extensions at target version (target 100%) or named un-upgradable with a reason.
  - Acceptance: each enabled extension is at its target version or named as un-upgradable with the reason
  - Technical: a matrix of enabled vs available versions across every database, not just the default one (distinct from J-EXT-23 - 04 upgrades enabled extensions, 23 audits which update paths pruning removed) Benchmark ALTER EXTENSION UPDATE (src-pg-alterextension.md); SOTA src-pg-alterextension.md; check C-EXT-04.
  - Does not: does not downgrade (J-EXT-24) or install extensions the wheel lacks


- **J-EXT-05 know which extension costs me disk**
  - Actor: operator. Trigger: the install is large.
  - Kind: new (toolkit); no product does it. Action: report.
  - Serves: know the disk budget before it fills - measure bytes per extension attributed; unattributed bytes (target 0).
  - Acceptance: a report lists the bytes per extension (library and share files)
  - Technical: attribution per extension from its control file's files, not a directory guess (distinct from J-EXT-09 - 05 reports disk per extension, 09 reduces vector storage) (this run's design) Benchmark PostgreSQL 18.6 (src-pg-createextension.md); SOTA src-pg-createextension.md; check C-EXT-05.
  - Does not: does not do what J-EXT-09 does (cut vector storage without destroying search quality)


- **J-EXT-06 choose the right vector index for my data size and query pattern**
  - Actor: developer with a vector table. Trigger: the table grows past exact-search speed.
  - Kind: new (toolkit); no product does it. Action: act.
  - Serves: use vectors, graphs and text - measure recall@10 and p95 latency for the recommended index vs exact search; parameters stated.
  - Acceptance: a recommendation (HNSW vs IVFFlat, parameters) with the reasoning and a measured recall/latency comparison
  - Technical: measures recall against exact search on the user's own data before recommending, and weighs DiskANN (pgvectorscale) against HNSW/IVFFlat for the user's data size (distinct from J-EXT-07 - 06 chooses an ANN index, 07 watches its build) Benchmark pgvectorscale (src-tool-pgvectorscale.md); SOTA src-paper-hnsw.md; check C-EXT-06.
  - Does not: does not do what J-EXT-07 does (see an ANN index build progress and know whether it is stuck)


- **J-EXT-07 see an ANN index build progress and know whether it is stuck**
  - Actor: developer waiting on an index build. Trigger: CREATE INDEX ... USING hnsw runs long.
  - Kind: new (toolkit); no product does it. Action: report.
  - Serves: use vectors, graphs and text - measure build phase and rows done reported (target: readable at any sample); stuck detection lag.
  - Acceptance: progress (phase, rows done) is reported or a reason it cannot be is given
  - Technical: separates "building" from "waiting on a lock" from "idle" using server state (distinct from J-EXT-06 - 07 monitors the build, 06 chooses the index) Benchmark pgvector (src-vec-pgvector.md); SOTA src-pg-progress-reporting.md; check C-EXT-07.
  - Does not: does not do what J-EXT-06 does (choose the right vector index for my data size and query pattern)


- **J-EXT-08 migrate a vector column to a new dimension without losing the table**
  - Actor: developer who changed the embedding model. Trigger: the new model outputs a different size.
  - Kind: new (toolkit); no product does it. Action: act.
  - Serves: use vectors, graphs and text - measure downtime seconds stated; rows backfilled = 100%; index rebuild time.
  - Acceptance: the column is altered with a plan that states the downtime, or a new column is filled beside the old one
  - Technical: a staged plan (new column, backfill, index, swap) with the index rebuild cost measured (distinct from J-EXT-09 - 08 changes vector dimension, 09 changes vector precision) Benchmark pgvector (src-vec-pgvector.md); SOTA src-vec-pgvector.md; check C-EXT-08.
  - Does not: does not do what J-EXT-09 does (cut vector storage without destroying search quality)


- **J-EXT-09 cut vector storage without destroying search quality**
  - Actor: developer with too many embeddings. Trigger: the vector table dominates disk.
  - Kind: new (toolkit); no product does it. Action: act.
  - Serves: use vectors, graphs and text - measure recall loss in percentage points at the chosen quantization (measured before the storage win).
  - Acceptance: a quantization choice (halfvec, bit) is offered with its measured recall loss
  - Technical: the recall loss is measured on the user's data before the storage win is taken (distinct from J-EXT-08 - 09 changes precision, 08 changes dimension) Benchmark pgvector (src-vec-pgvector.md); SOTA src-vec-pgvector.md; check C-EXT-09.
  - Does not: does not do what J-EXT-08 does (migrate a vector column to a new dimension without losing the table)


- **J-EXT-10 know whether my keyword or my vector side is winning, and tune the blend**
  - Actor: developer tuning hybrid search. Trigger: hybrid results feel wrong.
  - Kind: new (toolkit); no product does it. Action: report.
  - Serves: use vectors, graphs and text - measure nDCG on a labelled set (reported); rank contribution per side (target: both sides non-zero).
  - Acceptance: a report shows each side's rank contribution and a blended ranking with a stated fusion rule
  - Technical: the fusion rule is explicit (RRF vs weighted) and the weights are derived from measured contribution (distinct from J-EXT-19 - 10 tunes hybrid ranking weights, 19 diffs statement statistics) Benchmark ParadeDB (src-tool-paradedb.md); SOTA src-paper-rrf.md; check C-EXT-10.
  - Does not: does not do what J-EXT-19 does (compare statement statistics before and after a change)


- **J-EXT-11 know which spatial index to build and whether it is being used**
  - Actor: developer storing locations. Trigger: geometry queries get slow.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: act.
  - Serves: use vectors, graphs and text - measure GiST index used in the plan for the target query (target yes); seq scans (target 0).
  - Acceptance: a GiST index exists, EXPLAIN shows it used for the query, and the operator class matches the operator
  - Technical: checks index usage in the actual plan, not only its existence (distinct from J-EXT-13 - 11 picks the spatial index, 13 gets the units right) Benchmark PostGIS (src-geo-dbmanagement.md); SOTA src-geo-dbmanagement.md; check C-EXT-11.
  - Does not: does not do what J-EXT-13 does (get distances in the units I mean, not degrees)


- **J-EXT-12 find invalid geometries before they break spatial queries**
  - Actor: developer importing shapes. Trigger: data arrives from a file.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: report.
  - Serves: use vectors, graphs and text - measure invalid geometries listed with reasons (target all); repaired explicitly (target all accepted).
  - Acceptance: invalid rows are listed with the validity reason and can be repaired explicitly
  - Technical: a full-table audit with per-row reasons and an explicit repair list, not an auto-fix (distinct from J-EXT-13 - 12 audits geometry validity, 13 measures distances) Benchmark PostGIS (src-geo-stisvalid.md); SOTA src-geo-stisvalid.md; check C-EXT-12.
  - Does not: does not do what J-EXT-13 does (get distances in the units I mean, not degrees)


- **J-EXT-13 get distances in the units I mean, not degrees**
  - Actor: developer measuring distances. Trigger: a distance query returns a strange small number.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: act.
  - Serves: use vectors, graphs and text - measure distance units stated; degree-based distances flagged (target 0).
  - Acceptance: the query uses geography or a projected CRS, the units are stated in the result, and a degree-based distance is flagged
  - Technical: a check that flags degree-based distance on a geographic CRS and suggests the right operator (distinct from J-EXT-12 - 13 measures in the right units, 12 repairs invalid shapes) Benchmark PostGIS (src-geo-dbmanagement.md); SOTA src-geo-dbmanagement.md; check C-EXT-13.
  - Does not: does not do what J-EXT-12 does (find invalid geometries before they break spatial queries)


- **J-EXT-14 discover the labels and properties my graph actually has**
  - Actor: developer querying a graph. Trigger: an AGE graph exists.
  - Kind: new (toolkit); no product does it. Action: report.
  - Serves: use vectors, graphs and text - measure labels, edge labels and property keys with counts (target: all discovered).
  - Acceptance: labels, edge labels and property keys are listed with counts
  - Technical: a discovery call over the graph's own catalogue rather than a written-down schema (distinct from J-EXT-15 - 14 discovers the graph schema, 15 passes values into cypher safely) Benchmark Apache AGE (src-age-docs.md); SOTA src-age-docs.md; check C-EXT-14.
  - Does not: does not do what J-EXT-15 does (pass user values into cypher without injection)


- **J-EXT-15 pass user values into cypher without injection**
  - Actor: developer building cypher strings. Trigger: a user supplies a value.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: recommend.
  - Serves: use vectors, graphs and text - measure injection attempt treated as data (target 100%); executed fragments (target 0).
  - Acceptance: the value is a bound parameter, and a test with a quote and a comment proves it is data
  - Technical: a parameterized cypher helper with an injection regression test, which the AGE examples do not show (distinct from J-EXT-14 - 15 parameterizes cypher, 14 discovers its labels) Benchmark Apache AGE (src-age-docs.md); SOTA src-age-docs.md; check C-EXT-15.
  - Does not: does not do what J-EXT-14 does (discover the labels and properties my graph actually has)


- **J-EXT-16 see whether my cron jobs ran, failed or overlapped**
  - Actor: operator with scheduled jobs. Trigger: a job is late or wrong.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: report.
  - Serves: turn on what I need and know it works - measure jobs with run history; overlaps flagged (target 100% of overlapping intervals).
  - Acceptance: a report lists each job with its last runs, outcomes and duration, and flags overlaps
  - Technical: overlap detection by comparing run intervals per job, which the history view alone does not name (distinct from J-EXT-17 - 16 observes cron runs, 17 prevents overlapping runs) Benchmark pg_cron (src-cron-pgcron.md); SOTA src-cron-pgcron.md; check C-EXT-16.
  - Does not: does not do what J-EXT-17 does (stop a cron job from running twice at once)


- **J-EXT-17 stop a cron job from running twice at once**
  - Actor: operator scheduling a long job. Trigger: a job outlives its interval.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: recommend.
  - Serves: turn on what I need and know it works - measure delayed run reported (target 1); concurrent runs observed (target 0, pg_cron serializes).
  - Acceptance: a delayed run is reported with its reason, and an optional advisory lock guards the job body
  - Technical: a lock helper around the scheduled SQL, with the skip recorded where the operator sees it (distinct from J-EXT-16 - 17 locks a job against overlap, 16 reports what ran; an advisory lock inside the job body is this run's addition) Benchmark pg_cron (src-cron-pgcron.md); SOTA src-cron-pgcron.md; check C-EXT-17.
  - Does not: does not do what J-EXT-16 does (see whether my cron jobs ran, failed or overlapped)


- **J-EXT-18 find rows despite typos**
  - Actor: developer writing a search box. Trigger: a user mistypes a name.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: report.
  - Serves: use vectors, graphs and text - measure recall of typo'd queries vs exact, with the threshold named; index used (target yes).
  - Acceptance: fuzzy matches are returned ranked by similarity, with a threshold named
  - Technical: a ranked similarity with a GIN index able to serve the operator, not a full scan (distinct from J-EXT-10 - 18 fuzzy text search, 10 fuses vector and keyword rankings) Benchmark pg_trgm (src-pg-trgm.md); SOTA src-pg-trgm.md; check C-EXT-18.
  - Does not: does not do what J-EXT-10 does (know whether my keyword or my vector side is winning, and tune the blend)


- **J-EXT-19 compare statement statistics before and after a change**
  - Actor: developer tuning queries. Trigger: an optimisation is attempted.
  - Kind: new (toolkit); no product does it. Action: report.
  - Serves: keep performance from regressing - measure top movers by total time between snapshots; statements matched across restarts.
  - Acceptance: a snapshot of pg_stat_statements is taken, the change applied, another snapshot taken, and the top movers reported
  - Technical: a normalized diff (calls, total time, rows) that survives server restarts and parameter changes (distinct from J-EXT-10 - 19 diffs statement stats, 10 tunes a ranking) Benchmark pg_stat_statements (src-pg-stat-statements.md); SOTA src-pg-stat-statements.md; check C-EXT-19.
  - Does not: does not do what J-EXT-10 does (know whether my keyword or my vector side is winning, and tune the blend)


- **J-EXT-20 group points into hexagonal cells for aggregation and indexing**
  - Actor: developer bucketing points on a map. Trigger: a map has too many points.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: act.
  - Serves: use vectors, graphs and text - measure points per cell at the chosen resolution; h3 index used (target yes).
  - Acceptance: points are assigned an h3 cell at a chosen resolution, aggregated per cell, and the h3 index is used by the query
  - Technical: a resolution advisor from the expected points-per-cell, and an index on the h3 column (distinct from J-EXT-11 - 20 buckets points hexagonally, 11 advises the spatial index) Benchmark h3-pg (src-h3-api.md); SOTA src-h3-api.md; check C-EXT-20.
  - Does not: does not do what J-EXT-11 does (know which spatial index to build and whether it is being used)


- **J-EXT-22 recreate exactly this extension set, with versions, somewhere else**
  - Actor: developer reproducing an environment. Trigger: a colleague or CI must match my database.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: act.
  - Serves: turn on what I need and know it works - measure extensions reproduced elsewhere / manifest entries (target 100%); impossible ones named (target all).
  - Acceptance: a manifest of enabled extensions and versions is exported, and applying it elsewhere reproduces the set or names the impossible ones
  - Technical: versions are pinned per database and the apply step reports mismatches instead of failing midway (distinct from J-EXT-03 - 22 reproduces a set, 03 resolves what creating it needs) Benchmark PostgreSQL 18.6 (src-pg-createextension.md); SOTA src-pg-createextension.md; check C-EXT-22.
  - Does not: does not do what J-EXT-03 does (enable an extension whose dependencies are missing, and understand the failure)


- **J-EXT-23 know which extension upgrade paths this wheel's prune mode removed**
  - Actor: operator of the wheel. Trigger: a PRUNE_MODE is chosen at build time.
  - Kind: new (toolkit); no product does it. Action: report.
  - Serves: keep extensions working across upgrades - measure update targets unreachable due to pruning (listed per extension).
  - Acceptance: a report lists, per extension, the update scripts present and the target versions unreachable because of pruning
  - Technical: the report is generated from the shipped script files, so it describes this wheel exactly, not a generic upstream (distinct from J-EXT-04 - 23 audits pruned update paths, 04 upgrades what is enabled) Benchmark PostgreSQL 18.6 (src-pg-alterextension.md); SOTA src-pg-alterextension.md; check C-EXT-23.
  - Does not: does not rebuild the missing scripts


- **J-EXT-24 go back to the previous extension version when the new one breaks**
  - Actor: operator after a bad extension upgrade. Trigger: an ALTER EXTENSION UPDATE made something fail.
  - Kind: new (toolkit); no product does it. Action: recommend.
  - Serves: keep extensions working across upgrades - measure downgrade works again afterwards (target 1); downgrade paths found / needed.
  - Acceptance: the downgrade target is named, its path exists, and the extension works again afterwards
  - Technical: the previous version and its script path are recorded before the upgrade so a downgrade is possible (distinct from J-EXT-04 - 04 upgrades enabled extensions, 24 goes back after a bad upgrade) Benchmark PostgreSQL 18.6 (src-pg-alterextension.md); SOTA src-pg-alterextension.md; check C-EXT-24.
  - Does not: does not fabricate a downward script nor restore a whole database


- **J-EXT-26 see at a glance which extensions differ between my databases**
  - Actor: operator with many databases. Trigger: a bug appears in one environment.
  - Kind: new (toolkit); no product does it. Action: report.
  - Serves: keep extensions working across upgrades - measure databases x extensions covered (target all); outliers named (target all).
  - Acceptance: a matrix of databases x extensions with versions shows the differences and names the odd one out
  - Technical: the matrix is across all databases in one call, highlighting the outliers Benchmark PostgreSQL 18.6 (src-pg-createextension.md); SOTA src-pg-createextension.md; check C-EXT-26.
  - Does not: Not a test framework or a package manager: it provides the database and fixtures for the set the wheel carries.


- **J-TST-01 use PostgreSQL in pytest with no setup**
  - Actor: developer. Trigger: a test needs a database.
  - Kind: improve (toolkit); exists today (documented, not yet checked). Action: act.
  - Serves: use PostgreSQL in pytest with no setup - measure seconds to a first test database; setup failures (target 0).
  - Acceptance: fixtures hand the test a connection, a URI and a database; options configure the server
  - Technical: the server comes from the wheel, so no system PostgreSQL and no Docker is needed Benchmark pytest-postgresql (src-pytest-postgresql-pypi.md); SOTA n/a; check C-TST-01.
  - Does not: does not assert application behaviour


- **J-TST-03 ship the app and have it work on a machine with no PostgreSQL**
  - Actor: developer shipping a Postgres-backed app. Trigger: pip install runs.
  - Kind: improve (toolkit); exists today (documented, not yet checked). Action: act.
  - Serves: ship an app carrying its database - measure clean-machine install success (target 1); app starts its server (target 1).
  - Acceptance: the wheel installs and the app starts its own server on a clean machine
  - Technical: a larger extension set and operational features in the same wheel Benchmark embedded-postgres (src-embedded-postgres-pypi.md); SOTA n/a; check C-TST-03.
  - Does not: does not handle PyPI publication or a store's review


- **J-TST-04 give every xdist worker its own isolated server**
  - Actor: developer with a parallel suite. Trigger: pytest -n auto.
  - Kind: new (toolkit); no product does it. Action: act.
  - Serves: run tests in parallel safely - measure workers running concurrently at -n 4; cross-worker collisions (target 0); orphan servers after (target 0).
  - Acceptance: N workers run concurrently, each with its own data dir and sockets, and no cross-worker interference
  - Technical: isolation derived from the worker id, with orphan cleanup after a worker dies (distinct from J-TST-14 - 04 gives each worker its own server, 14 balances which tests each worker runs) Benchmark pytest-postgresql (src-pytest-postgresql-pypi.md); SOTA src-pytest-xdist.md; check C-TST-04.
  - Does not: does not do what J-TST-14 does (split the suite across workers by measured duration, not by file count)


- **J-TST-05 roll every test back so each starts from the same state**
  - Actor: developer with fast, independent tests. Trigger: each test opens a transaction.
  - Kind: improve (toolkit); exists today (documented, not yet checked). Action: act.
  - Serves: use PostgreSQL in pytest with no setup - measure writes surviving a test (target 0); schema and seed intact (target 100%).
  - Acceptance: the test's writes disappear afterwards while the schema and seeded data remain
  - Technical: savepoint-based nesting, so a test that commits inside still rolls back to the outer savepoint (distinct from J-DAT-19 - this job prevents a test's writes from persisting; J-DAT-19 detects a data difference) Benchmark Django (src-django-testing.md); SOTA src-pg-savepoint.md; check C-TST-05.
  - Does not: does not do what J-DAT-19 does (know a migration moved all the data and exactly the data)


- **J-TST-06 point Django's test database at the embedded server**
  - Actor: Django developer. Trigger: pytest-django or manage.py test runs.
  - Kind: improve (toolkit); exists today (documented, not yet checked). Action: act.
  - Serves: use PostgreSQL in pytest with no setup - measure suite pass rate with the embedded server and no external PostgreSQL (target 100%).
  - Acceptance: DATABASES carries the embedded URI and the suite runs with no external PostgreSQL
  - Technical: the settings injection respects Django's own test-database creation (test_<name>) instead of bypassing it Benchmark Django (src-django-testing.md); SOTA src-django-testing.md; check C-TST-06.
  - Does not: does not replace pytest-django's settings management


- **J-TST-07 get an engine and session bound to the embedded server**
  - Actor: SQLAlchemy developer. Trigger: an ORM test needs a connection.
  - Kind: improve (toolkit); exists today (documented, not yet checked). Action: report.
  - Serves: use PostgreSQL in pytest with no setup - measure engine/session tests passing; connections surviving teardown (target 0).
  - Acceptance: create_engine(pg_uri) yields a working engine, a session fixture commits and rolls back
  - Technical: the URL comes from the running server, and pool settings are chosen for tests (NullPool or rollback) (distinct from J-TST-36 - 07 binds an engine to the server, 36 chooses the pool that isolates tests) Benchmark SQLAlchemy (src-sqlalchemy-engine.md); SOTA src-sqlalchemy-engine.md; check C-TST-07.
  - Does not: does not do what J-TST-36 does (choose pooling that cannot leak state between tests)


- **J-TST-08 run my migrations up before a test and down after it, against a real database**
  - Actor: developer with migrations. Trigger: a test asserts migrated behaviour.
  - Kind: improve (toolkit); exists today (documented, not yet checked). Action: recommend.
  - Serves: use PostgreSQL in pytest with no setup - measure migrations up (target head); downgrade back to base (target 1); schema diff after downgrade (target 0).
  - Acceptance: alembic upgrade head runs, the test runs, downgrade returns to base
  - Technical: each migration's downgrade is exercised, which create_all() never does Benchmark Alembic (src-alembic.md); SOTA src-alembic.md; check C-TST-08.
  - Does not: does not write migrations


- **J-TST-09 override the database dependency so an API test uses the embedded server**
  - Actor: FastAPI developer. Trigger: TestClient runs against the app.
  - Kind: improve (toolkit); exists today (documented, not yet checked). Action: act.
  - Serves: use PostgreSQL in pytest with no setup - measure overridden dependencies per test; overrides left set after (target 0).
  - Acceptance: app.dependency_overrides uses the embedded session, and the override is cleared afterwards
  - Technical: a real database behind the override (not a mock), cleaned per test Benchmark FastAPI (src-fastapi-testing.md); SOTA src-fastapi-testing-deps.md; check C-TST-09.
  - Does not: does not mock the database (it uses a real one)


- **J-TST-12 run the same tests with and without a system database service and know which path is exercised**
  - Actor: maintainer of CI. Trigger: CI has a service-container option.
  - Kind: new (toolkit); no product does it. Action: act.
  - Serves: use PostgreSQL in pytest with no setup - measure matrix legs (embedded vs service) and pass rate per leg (target 100%).
  - Acceptance: the workflow declares a matrix and each leg states whether it used the embedded server or the service container
  - Technical: the matrix proves the embedded server is equivalent to a stock server on the same suite, a differential test (distinct from J-TST-13 - 12 compares the embedded server with a stock one, 13 proves the built wheel installs) Benchmark GitHub Actions (src-gha-services.md); SOTA src-gha-services.md; check C-TST-12.
  - Does not: does not do what J-TST-13 does (prove the built wheel works after install, not just the source checkout)


- **J-TST-13 prove the built wheel works after install, not just the source checkout**
  - Actor: maintainer of the wheel. Trigger: cibuildwheel builds a wheel.
  - Kind: improve (toolkit); exists today (documented, not yet checked). Action: act.
  - Serves: ship an app carrying its database - measure wheel smoke pass rate per platform (target 100%); source-tree-only runs (target 0).
  - Acceptance: the wheel installs into a clean environment and a smoke test starts a server
  - Technical: the smoke test runs inside the built wheel's environment, catching pginstall path bugs Benchmark cibuildwheel (src-cibuildwheel.md); SOTA src-cibuildwheel.md; check C-TST-13.
  - Does not: Not a test framework or a package manager: it provides the database and fixtures for the set the wheel carries.


- **J-TST-14 split the suite across workers by measured duration, not by file count**
  - Actor: developer with long tests. Trigger: parallel runs finish unevenly.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: act.
  - Serves: run tests in parallel safely - measure makespan at -n N vs even split (tolerance stated); worker imbalance.
  - Acceptance: a shard map from recorded durations balances the workers within a stated tolerance
  - Technical: durations recorded from this suite, re-balanced on request, with the makespan reported before and after (distinct from J-TST-04 - 14 balances tests across workers, 04 isolates their servers) Benchmark pytest-split (src-tool-pytest-split.md); SOTA src-tool-pytest-split.md; check C-TST-14.
  - Does not: does not do what J-TST-04 does (give every xdist worker its own isolated server)


- **J-TST-15 quarantine a flaky test without hiding a real bug**
  - Actor: developer with an intermittently failing test. Trigger: a test fails and passes on re-run.
  - Kind: new (toolkit); no product does it. Action: recommend.
  - Serves: use PostgreSQL in pytest with no setup - measure quarantined tests with recorded history; expiry date.
  - Acceptance: the test is marked, its history recorded, and its database state reset between attempts
  - Technical: the quarantine list carries evidence (attempts, failure texts) and expires (distinct from J-TST-35 - 15 marks an individual flaky test, 35 measures resource growth over cycles) Benchmark pytest-rerunfailures (src-pytest-rerunfailures.md); SOTA src-pytest-rerunfailures.md; check C-TST-15.
  - Does not: does not do what J-TST-35 does (know the plugin does not leak processes, file descriptors or shared memory over a long run)


- **J-TST-16 catch an unintended change in a query's result shape or values**
  - Actor: developer changing SQL output. Trigger: a query or schema changes.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: act.
  - Serves: use PostgreSQL in pytest with no setup - measure snapshot diffs accepted or rejected (target: every diff reviewed); silent updates (target 0).
  - Acceptance: the result is snapshotted and a diff shows exactly what changed, to be accepted or rejected
  - Technical: deterministic normalization (ordered rows, stable types) so the snapshot diff is meaningful (distinct from J-DAT-19 - 16 snapshots a query's output in a test, 19 compares two databases after a migration) Benchmark pytest-snapshot (src-pytest-snapshot.md); SOTA src-pytest-snapshot.md; check C-TST-16.
  - Does not: does not do what J-DAT-19 does (know a migration moved all the data and exactly the data)


- **J-TST-19 request exactly the extensions a test needs and get a database with them**
  - Actor: developer testing extension-dependent code. Trigger: a test names extensions.
  - Kind: improve (toolkit); exists today (documented, not yet checked). Action: act.
  - Serves: use PostgreSQL in pytest with no setup - measure requested extensions installed (target 100%); leakage to other tests (target 0).
  - Acceptance: a fixture creates them in the test database (or a template) and the test sees them installed
  - Technical: a per-test extension set on top of a template, not a global one Benchmark PostgreSQL 18.6 (src-pg-createextension.md); SOTA src-pg-createextension.md; check C-TST-19.
  - Does not: does not install extensions the wheel lacks


- **J-TST-24 generate edge-case data instead of hand-writing three examples**
  - Actor: developer testing SQL that must hold for all inputs. Trigger: a query or constraint must be correct for any input.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: act.
  - Serves: trust my tests - measure counterexamples shrunk to minimal rows (target 1 per failure); inputs tried.
  - Acceptance: a property test runs generated inputs, and a counterexample is shrunk to a minimal failing row
  - Technical: generated values respect the schema's types, and the shrunk counterexample is inserted into the report as SQL (distinct from J-TST-25 - 24 generates inputs for a property, 25 measures whether tests would catch a mutant) Benchmark Hypothesis (src-hypothesis.md); SOTA src-hypothesis.md; check C-TST-24.
  - Does not: does not do what J-TST-25 does (know whether my tests would catch a bug, not just that they pass)


- **J-TST-25 know whether my tests would catch a bug, not just that they pass**
  - Actor: developer trusting a test suite. Trigger: a database helper is well tested by count.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: act.
  - Serves: trust my tests - measure mutation score per helper; surviving mutants listed.
  - Acceptance: mutations of the helper are killed by the tests, and survivors are listed
  - Technical: mutation score per helper, with the surviving mutants shown as concrete missed bugs (distinct from J-TST-24 - 25 scores test strength, 24 generates the inputs) Benchmark mutmut (src-mutmut.md); SOTA src-mutmut.md; check C-TST-25.
  - Does not: does not do what J-TST-24 does (generate edge-case data instead of hand-writing three examples)


- **J-TST-26 find wrong results in my query layer by comparing against an oracle**
  - Actor: developer hardening SQL generation. Trigger: a query builder or migration generates SQL.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: act.
  - Serves: trust my tests - measure oracle disagreements found and minimized queries; false positives.
  - Acceptance: generated SQL runs against the server, and a disagreement between oracles is reported with the query
  - Technical: oracles suited to a real server (ternary logic, differential against a simpler model), not random text (distinct from J-TST-24 - 26 fuzzes SQL against oracles, 24 generates values for one property) Benchmark SQLancer (src-sqlancer.md); SOTA src-sqlancer.md; check C-TST-26.
  - Does not: does not do what J-TST-24 does (generate edge-case data instead of hand-writing three examples)


- **J-TST-27 assert database behaviour from inside the database**
  - Actor: developer testing triggers and policies. Trigger: a trigger, constraint or RLS policy must be proven.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: act.
  - Serves: trust my tests - measure TAP assertions read by the runner (target 100%); unparsed output (target 0).
  - Acceptance: TAP assertions run in SQL and their results are read by the test runner
  - Technical: the assertion runs in the same transaction as the behaviour, so it sees what the server sees (distinct from J-TST-05 - 27 asserts inside the database, 05 rolls the test back) Benchmark pgTAP (src-pgtap.md); SOTA src-pgtap.md; check C-TST-27.
  - Does not: does not do what J-TST-05 does (roll every test back so each starts from the same state)


- **J-TST-28 pin the clock so now() and timestamps are reproducible**
  - Actor: developer testing time-dependent data. Trigger: a test depends on the current time.
  - Kind: new (toolkit); no product does it. Action: act.
  - Serves: determinism for my tests - measure tests stable across a real date change (target 100%); clock sources pinned (target 2: client and SQL).
  - Acceptance: the Python clock is frozen and the timestamp injected into SQL is fixed, so the same assertions pass tomorrow
  - Technical: both clocks (Python and the SQL session's) are pinned consistently (distinct from J-TST-33 - 28 pins time, 33 interleaves two connections) Benchmark freezegun (src-freezegun.md); SOTA src-pg-functions-datetime.md; check C-TST-28.
  - Does not: does not do what J-TST-33 does (reproduce a race between two connections deterministically)


- **J-TST-29 fail the build when a query gets slower, not when it is slow**
  - Actor: developer guarding performance. Trigger: a change touches a hot path.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: act.
  - Serves: keep performance from regressing - measure p95 per guarded query vs stored baseline; regressions beyond noise (target detected).
  - Acceptance: a benchmark runs, statistics are compared with a stored baseline, and a regression beyond the noise fails
  - Technical: the baseline is per machine class, so a laptop is not compared with CI (distinct from J-TST-30 - 29 fails on a regression, 30 reports a load) Benchmark pytest-benchmark (src-pytest-benchmark.md); SOTA src-pytest-benchmark.md; check C-TST-29.
  - Does not: does not do what J-TST-30 does (stress the server at a realistic concurrent load and keep the result)


- **J-TST-30 stress the server at a realistic concurrent load and keep the result**
  - Actor: operator preparing for load. Trigger: before a release.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: act.
  - Serves: keep performance from regressing - measure TPS and p95 latency at stated clients/duration, with server settings recorded.
  - Acceptance: pgbench runs a workload at stated clients/duration, and latency and TPS are recorded with the settings
  - Technical: the embedded server's settings are recorded with the numbers, so a result can be reproduced (distinct from J-TST-29 - 30 measures a load, 29 gates it) Benchmark pgbench (src-pgbench.md); SOTA src-pgbench.md; check C-TST-30.
  - Does not: does not do what J-TST-29 does (fail the build when a query gets slower, not when it is slow)


- **J-TST-31 seed a database with plausible, referentially valid data**
  - Actor: developer needing realistic data. Trigger: a demo or a test needs volume.
  - Kind: new (toolkit); no product does it. Action: act.
  - Serves: realistic data for my tests - measure rows per locale generated; FK violations (target 0); seed reproduces the dataset (target exact).
  - Acceptance: rows are generated per locale and inserted respecting foreign keys, with the seed recorded for reproducibility
  - Technical: referential integrity is enforced during generation, and the seed reproduces the dataset exactly (distinct from J-TST-37 - 31 generates data, 37 loads real data) Benchmark Faker (src-faker.md); SOTA src-faker.md; check C-TST-31.
  - Does not: does not do what J-TST-37 does (load a real dump into the test database before the suite)


- **J-TST-33 reproduce a race between two connections deterministically**
  - Actor: developer testing concurrency. Trigger: a counter or a booking must be safe under concurrency.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: act.
  - Serves: test my app against database failures - measure interleavings run; conflicting outcomes observed (target exactly 1 per case).
  - Acceptance: two sessions interleave at a controlled point, and exactly one of the conflicting outcomes happens
  - Technical: a barrier between the two sessions, not a sleep, and the interleaving is stated in the test (distinct from J-TST-28 - 33 interleaves two connections, 28 pins the clock) Benchmark PostgreSQL isolation tester (src-isolationtester.md); SOTA src-pg-transaction-iso.md; check C-TST-33.
  - Does not: does not do what J-TST-28 does (pin the clock so now() and timestamps are reproducible)


- **J-TST-34 prove an upgrade from the previous wheel keeps a user's data and tests green**
  - Actor: maintainer of the wheel. Trigger: a new wheel is released.
  - Kind: new (toolkit); no product does it. Action: recommend.
  - Serves: move between PostgreSQL versions safely - measure old-wheel cluster upgraded (target 1); suite pass rate after (target 100%); data comparison (target exact).
  - Acceptance: a cluster created by the old version is upgraded, the suite runs against it, and the data matches
  - Technical: the old wheel is installed from a release, not from the source tree, so the test exercises the real upgrade path (distinct from J-DAT-30 - 34 tests the upgrade path from the previous wheel, 30 performs an upgrade) Benchmark pg_upgrade (src-pg-upgrade.md); SOTA src-pg-upgrade.md; check C-TST-34.
  - Does not: does not publish the wheel; it proves the path


- **J-TST-35 know the plugin does not leak processes, file descriptors or shared memory over a long run**
  - Actor: operator running many tests. Trigger: hundreds of server start/stop cycles.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: report.
  - Serves: keep running without a babysitter - measure fd, process and SysV deltas after N cycles (target flat within noise).
  - Acceptance: reference-count growth across soak cycles is reported, and fd, process and SysV segment counts are sampled alongside
  - Technical: the resources are counted across cycles, with the postmaster count asserted after each (distinct from J-TST-15 - 35 measures resources over cycles, 15 quarantines one flaky test) Benchmark pytest-leaks (src-tool-pytest-leaks.md); SOTA src-tool-pytest-leaks.md; check C-TST-35.
  - Does not: does not do what J-TST-15 does (quarantine a flaky test without hiding a real bug)


- **J-TST-36 choose pooling that cannot leak state between tests**
  - Actor: developer with ORM tests. Trigger: an engine is shared or created per test.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: act.
  - Serves: run tests in parallel safely - measure connections surviving a test (target 0); pool class asserted.
  - Acceptance: the pool class is right for the test (NullPool or a rolled-back connection), and a test proves no connection survives
  - Technical: the choice is asserted by a leak test, not left to the user's memory (distinct from J-TST-04 - 36 isolates connections per test, 04 isolates servers per worker) Benchmark SQLAlchemy (src-sqlalchemy-engine.md); SOTA src-sqlalchemy-engine.md; check C-TST-36.
  - Does not: does not do what J-TST-04 does (give every xdist worker its own isolated server)


- **J-TST-37 load a real dump into the test database before the suite**
  - Actor: developer needing realistic data. Trigger: fixtures must match production shapes.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: recommend.
  - Serves: move data in and out safely - measure restored row counts vs the archive (target 100%); restore time.
  - Acceptance: a custom-format archive restores into the test database and the row counts match the archive's
  - Technical: the wrapper verifies the restored counts against the archive instead of trusting the exit code (distinct from J-DAT-02 - 37 loads a realistic dump for tests, 2 is the general dump/restore) Benchmark pg_restore (src-pg-restore.md); SOTA src-pg-restore.md; check C-TST-37.
  - Does not: does not do what J-DAT-02 does (dump and restore a database without surprises)


- **J-TST-38 notice a test that generates far more WAL than it should**
  - Actor: developer tuning a busy test. Trigger: a test does a bulk write.
  - Kind: new (toolkit); no product does it. Action: act.
  - Serves: know the disk budget before it fills - measure WAL bytes per test vs budget; offenders named (target all over budget).
  - Acceptance: WAL bytes before and after are compared, and a per-test budget fails the offender
  - Technical: a per-test WAL budget attributed to the test, not a global server counter (distinct from J-SRV-06 - 38 budgets WAL per test, 6 predicts WAL growth for the server's disk) Benchmark pgbench (src-pgbench.md); SOTA src-pg-wal-config.md; check C-TST-38.
  - Does not: does not do what J-SRV-06 does (know before the disk fills whether WAL growth will exhaust it)


- **J-TST-39 get the database state that made a test fail, without re-running it**
  - Actor: developer debugging a failed test. Trigger: a test fails.
  - Kind: improve (toolkit); exists today (documented, not yet checked). Action: act.
  - Serves: trust my tests - measure a dump exists for every failed test (target 100%), filtered to touched tables where knowable.
  - Acceptance: a dump of the test database (schema and relevant rows) is kept beside the failure report, and its path is printed
  - Technical: the dump is taken automatically at failure, filtered to the tables the test touched (the tables in its SQL, or all user tables when the SQL cannot be parsed) (distinct from J-TST-37 - 39 keeps a failed test's state, 37 loads a fixture) Benchmark pg_dump (src-pg-dump.md); SOTA src-pg-dump.md; check C-TST-39.
  - Does not: does not do what J-TST-37 does (load a real dump into the test database before the suite)


- **J-TST-40 prove inside the suite that a backup of the test database restores**
  - Actor: developer trusting the test database. Trigger: a test depends on backup/restore.
  - Kind: gap (toolkit); a competitor does it, we do not. Action: act.
  - Serves: trust my tests - measure restore-proof tests passing (target 1); row-count probe equal (target exact).
  - Acceptance: the suite takes a backup, restores it into a scratch database and compares a row-count probe
  - Technical: the restore is a test fixture, so a broken backup fails the suite rather than a drill later (distinct from J-DAT-03 - 40 is a suite fixture, 03 is an operator's drill) Benchmark pgBackRest (src-tool-pgbackrest.md); SOTA src-pg-pitr.md; check C-TST-40.
  - Does not: does not do what J-DAT-03 does (take a backup I can prove restores)


- **J-TST-42 know the server settings in force for each test run**
  - Actor: developer reproducing a run. Trigger: a test result must be reproduced elsewhere.
  - Kind: new (toolkit); no product does it. Action: act.
  - Serves: trust my tests - measure settings recorded per run (target 1); differences from the last run listed (target all).
  - Acceptance: the effective settings (SHOW) are recorded per run with the server version and locale, and a difference from the last run is listed
  - Technical: a diff against the previous run's record, not a dump (distinct from J-TST-39 - 42 records the settings, 39 keeps the failed state) Benchmark PostgreSQL 18.6 (src-pg-config-setting.md); SOTA src-pg-config-setting.md; check C-TST-42.
  - Does not: does not capture the data or the log, only the effective server settings


- **J-TST-43 be sure every test server was stopped at the end**
  - Actor: developer running a big suite. Trigger: the session ends.
  - Kind: new (toolkit); no product does it. Action: act.
  - Serves: run tests in parallel safely - measure servers started and stopped in the ledger (target 100%); leaked servers failing the session (target all).
  - Acceptance: a ledger lists every server started and stopped, and a leaked one fails the session with its data dir
  - Technical: the ledger is written as servers start, so a crash's leak is visible next run Benchmark PostgreSQL 18.6 (src-pg-ctl.md); SOTA src-pg-ctl.md; check C-TST-43.
  - Does not: Not a test framework or a package manager: it provides the database and fixtures for the set the wheel carries.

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
