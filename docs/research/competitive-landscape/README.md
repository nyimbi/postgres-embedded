# Competitive landscape: embedded PostgreSQL for developers

Date: 2026-12-18. Run: `pfct/2026-12-18T02-59-58Z` on postgres-embedded 18.6.5.
Sources are archived under `docs/research/sources/` (registry `sources.yaml`, index `INDEX.md`).

## Framing

Market sentence: developers who need a real PostgreSQL inside their own process or machine (test suites, desktop apps, notebooks, small single-node services) and want it delivered by their language's package manager instead of a server install or a container runtime.

Assumptions inside the sentence, stated so they can be rejected:

- "real PostgreSQL" means the actual server, not a mock or an emulation;
- "inside their own machine" covers both a child process and an in-process engine (WASM);
- "delivered by the package manager" means pip/npm/conda, not apt/homebrew and not a Docker image.

Three readings of the market, one chosen:

1. **Embedded database for apps** (chosen): the buyer ships a product that carries its own database. The job is packaging and lifecycle, and the competitor set is every library that puts a database inside an application.
2. **Test fixture market**: the buyer only wants a database during tests. Narrower, and it makes pytest plugins the whole market.
3. **Local development database market**: the buyer wants a disposable server while developing. Overlaps with Docker Compose and with system PostgreSQL.

Reading 1 is chosen because this repository's own README frames the product that way ("Use it for test suites..., desktop and CLI applications that ship their own database, notebooks..., small single-node services") and because it contains readings 2 and 3 as sub-jobs rather than replacing them. Reading 2 alone would rank a plugin that cannot ship a server as a peer of one that can; reading 3 alone would rank Docker as a peer, which is exactly the alternative this product removes.

The buyer, the job, the deployment model and the geography define the set: Python distribution, developer machine or CI runner, worldwide OSS, no hosted component.

## Plan

Sub-questions, each with the source class it was answered from:

| # | Question | Source class |
|---|---|---|
| Q1 | Who serves this buyer today with software? | OSS project docs and repositories (primary) |
| Q2 | Who does the job end to end, and on which platforms? | OSS project docs and repositories |
| Q3 | What does each do feature by feature (bundled server, extensions, fixtures, lifecycle, backup, upgrade, supervision)? | OSS project docs and repositories |
| Q4 | What does each charge and on what basis? | Not established: all found projects are free OSS; no pricing page was archived |
| Q5 | Who is winning, on what evidence? | Not established: no download or adoption figures were archived; repository stars were not captured as evidence |
| Q6 | What do buyers complain about? | Not established in this pass: no issue-tracker or forum sample was archived (recorded as a gap, not as agreement) |
| Q7 | What does the domain require? | PostgreSQL official documentation (regulator class) |
| Q8 | Who does the job today with no software? | The developer themselves (install PostgreSQL), an in-house team (shared dev database), a managed service. Share outsourced and labour cost: unknown, no archived evidence |

Queries run are logged verbatim under Search lanes. Inclusion criterion: a product a Python developer could use today to get PostgreSQL locally. Exclusion: generic database tooling, cloud-only managed services (mentioned in the market view, not profiled), and pages that were not about this job (most engine hits, see PRISMA).

## What was found, competitor by competitor

### C-01 pgserver (Oscar Moll) - src-pgserver-pypi, src-pgserver-github

- Job: pip-installable Postgres-backed Python app. Ships Postgres binaries in wheels for Linux, macOS and Windows plus a management layer.
- Lifecycle: `get_server(pgdata)`, refcounted cleanup across independent processes, handles running as root, Colab and containers.
- Extensions: bundles pgvector; PostGIS explicitly excluded.
- PostgreSQL version: stuck at 16.2, mid-2024 (recorded by its fork: "which had stopped at PostgreSQL 16.2 in mid-2024").
- pytest: a README example fixture, no plugin.
- Not documented: backup, PITR, major upgrade, supervision, health metrics, user/role management.

### C-02 embedded-postgres (Valeriy V. Pushkar) - src-embedded-postgres-pypi, src-embedded-postgres-github

- A fork of C-01 started 2026-09-07, aiming at current PostgreSQL (18.6), more wheel platforms, one wheel per platform, and contrib modules next to pgvector.
- Same lifecycle shape as C-01 (inherited), six wheel targets, 11-17 MB per wheel.
- Built without OpenSSL, documented for localhost or Unix-socket use.
- Not documented: backup, PITR, major upgrade, supervision, health metrics. The README is short and calls itself "Early".
- This is the direct ancestor of the target repository: the target is a fork of this fork (target HANDOFF.md, "A fork of `embedded-postgres` ... itself derived from `pgserver`"). Competitor and lineage at once.

### C-03 pytest-postgresql (dbfixtures) - src-pytest-postgresql-pypi, src-pytest-postgresql-github

- A pytest plugin, not a server distribution: `postgresql_proc` starts a server per session, `postgresql_noproc` attaches to one already running (Docker or CI), client fixtures hand tests a connection.
- Speed trick: the process fixture loads data once into a template database and the client fixture clones it per test.
- Requires an installed PostgreSQL (tested on >= 14) or an external server. No bundled binaries, no extension management, no backup or upgrade.

### C-04 Testcontainers for PostgreSQL - src-testcontainers-docs, src-testcontainers-pypi

- Runs PostgreSQL in a Docker container, from Java, Go, .NET, Node, Python, Rust.
- Python: `pip install testcontainers[postgres]`, `PostgresContainer("postgres:16")`, `get_connection_url()` for SQLAlchemy.
- Requires a Docker runtime. Extensions exist only as far as the chosen image carries them. No backup, upgrade, supervision or health beyond container wait strategies.

### C-05 PGlite (Electric) - evaluated, not selected - src-pglite-about, src-pglite-github, src-simon-pglite

- PostgreSQL compiled to WASM, packaged for JS/TS runtimes (browser, Node, Bun, Deno), in-memory or persisted, ~3 MB gzipped, pgvector and PostGIS.
- Single user/connection by construction (Postgres single-user mode).
- Not a Python tool and not a multi-process server: rejected as a direct competitor, kept as the closest thing to "the database is a library" in another ecosystem. It is evidence the embedded-Postgres idea is being pursued elsewhere.

## Capability matrix

Legend: `yes` documented; `partial` documented in a limited form; `no` documented as absent or simply not offered; `?` not documented in the archived sources. Target column is this repository at 18.6.5 as read from its own README and HANDOFF.md.

| Capability | Target | pgserver | embedded-postgres | pytest-postgresql | testcontainers |
|---|---|---|---|---|---|
| Real PostgreSQL server | yes | yes | yes | yes | yes |
| Bundled server binaries (no system install) | yes | yes | yes | no | no |
| No Docker or container runtime | yes | yes | yes | partial (noproc can use one) | no |
| Python lifecycle API | yes | yes | yes | partial (fixtures) | partial (container) |
| Multi-process-safe cleanup | yes | yes | ? | no | yes (containers) |
| Extension management API | yes | no | no | no | no |
| Extended extension set (PostGIS, AGE, pgvector, 50+) | yes | no (pgvector only) | partial (contrib + pgvector) | no | partial (image-dependent) |
| Pytest fixtures | yes | no (example only) | no | yes | no |
| Backup and verified restore | yes | no | no | no | no |
| PITR / restore to point | yes | no | no | no | no |
| Major-version upgrade | yes | no | no | no | partial (image tag) |
| Supervision (restart on death) | yes | no | no | no | no |
| Health and metrics | yes | no | no | no | partial (wait strategies) |
| Windows wheels | yes | yes | yes | ? | yes (Docker Desktop) |
| Vector-store helpers | yes | no | no | no | no |
| Graph (AGE / cypher) helpers | yes | no | no | no | no |
| Database branching | yes | no | no | no | no |
| Dump / load helpers | yes | no | no | partial (SQL file loading) | no |
| User and role management | yes | partial (binary wrappers) | partial | no | partial (env vars) |

Rows are counted from the documented sources only. `?` is a research gap, not a negative: the next pass should read each project's issue tracker and changelog for lifecycle, multiprocess and Windows claims instead of leaving them unproven.

## PRISMA flow

- identified: 37 (records returned by six search queries)
- screened: 37 (title and snippet)
- included: 2 (src-pglite-about, src-simon-pglite)
- archived: 12 (2 from search, 10 from direct retrieval)

Exclusions: 35 records were irrelevant engine results (MDN pages about "plugin", "module", "embedded frames" and similar), excluded on title. Search did not surface any Python embedded-Postgres project directly; the set was reached through known project names and the PyPI JSON API, whose metadata gave the repository URLs. That is a real limitation of the search lane, not a claim that the market is small.

## Contradictions

- C-01's own README says it "includes pgvector ... but currently excludes postGIS" (src-pgserver-pypi), while C-02's README lists contrib modules shipped "alongside pgvector" (src-embedded-postgres-pypi). Different products, consistent facts; recorded so a later pass does not average them.
- C-05 is described as "simply Postgres in WASM" (src-pglite-about) and as single user/connection (src-pglite-github); both are true at once and the limitation is structural, not a missing feature.

No genuine source-against-source contradiction was found. This register is empty after the named searches, not because none was looked for.

## Limitations

- No adoption, download, star or revenue figures were archived: "who is winning" is unproven.
- User complaints: a first pass archived none; a second pass archived the pgserver issue tracker through the GitHub API (start failures on macOS 14 and unprivileged RHEL 9, a vector extension that does not create, Python 3.13 and port requests). pytest-postgresql's tracker was mostly maintainer chores and yielded no quotable user complaint beyond one comment; no forum or Stack Overflow sample was archived. The pain statement in target.yaml generalizes from the pgserver reports and says so.
- One search lane only (native, via RustXNG); the Ollama lane was absent (no key in the environment) and the corpus lane was not needed.
- Pricing: every product found is free OSS. Whether any buyer pays for an embedded-Postgres product in another form (support, managed CI database) was not established.
- GitHub HTML converts lossily; inline-code details are quoted from the PyPI JSON description where it exists.

## Sources

| id | tier | kind | credibility | url | fetched | archive |
|---|---|---|---|---|---|---|
| src-pglite-about | T2 | vendor_blog | 0.35 | https://pglite.dev/docs/about | 2026-12-18 | docs/research/sources/src-pglite-about.md |
| src-pglite-github | T2 | repo | 0.30 | https://github.com/electric-sql/pglite | 2026-12-18 | docs/research/sources/src-pglite-github.md |
| src-pgserver-pypi | T2 | oss | 0.60 | https://pypi.org/project/pgserver/ | 2026-12-18 | docs/research/sources/src-pgserver-pypi.md |
| src-pgserver-github | T2 | repo | 0.30 | https://github.com/orm011/pgserver | 2026-12-18 | docs/research/sources/src-pgserver-github.md |
| src-embedded-postgres-pypi | T2 | oss | 0.60 | https://pypi.org/project/embedded-postgres/ | 2026-12-18 | docs/research/sources/src-embedded-postgres-pypi.md |
| src-embedded-postgres-github | T2 | repo | 0.30 | https://github.com/kainpl/embedded-postgres | 2026-12-18 | docs/research/sources/src-embedded-postgres-github.md |
| src-pytest-postgresql-pypi | T2 | oss | 0.60 | https://pypi.org/project/pytest-postgresql/ | 2026-12-18 | docs/research/sources/src-pytest-postgresql-pypi.md |
| src-pytest-postgresql-github | T2 | repo | 0.30 | https://github.com/dbfixtures/pytest-postgresql | 2026-12-18 | docs/research/sources/src-pytest-postgresql-github.md |
| src-testcontainers-docs | T2 | vendor_blog | 0.35 | https://testcontainers.com/modules/postgresql/ | 2026-12-18 | docs/research/sources/src-testcontainers-docs.md |
| src-testcontainers-pypi | T2 | oss | 0.60 | https://pypi.org/project/testcontainers/ | 2026-12-18 | docs/research/sources/src-testcontainers-pypi.md |
| src-pg-pitr | T1 | regulator | 0.90 | https://www.postgresql.org/docs/current/continuous-archiving.html | 2026-12-18 | docs/research/sources/src-pg-pitr.md |
| src-simon-pglite | T2 | press | 0.60 | https://simonwillison.net/2024/Feb/23/pglite/ | 2026-12-18 | docs/research/sources/src-simon-pglite.md |

Class breakdown: five classes (regulator 1, oss 4, repo 4, vendor_blog 2, press 1). Independent of the vendors: the regulator (PostgreSQL) and the press source (Simon Willison). Every other source is the projects' own documentation, which is primary for "what the product does" and never independent for "how good it is".

## Decisions

- **Selected four software competitors and kept PGlite as an adjacent, unselected candidate.** Alternatives rejected: profiling Docker/PostgreSQL as a "competitor" (it is the incumbent workflow, covered in the market view below), and profiling managed services (different buyer, hosted, not local). Evidence that would reverse it: a Python embedded-Postgres project from search that I missed, or evidence that testcontainers is not the default testing answer.
- **Ranked by the four axes rather than by popularity**, because no adoption figure was archived. Evidence that would reverse it: download statistics or user surveys showing a different ranking.
- **Treated C-02 as a competitor even though it is the target's ancestor.** Rejected alternative: excluding the lineage as "not a competitor". The buyer chooses between them, so they compete; the lineage is recorded, not hidden.
- **Recorded `?` instead of guessing** in the matrix. Rejected alternative: filling cells from memory of these projects.
- **One archived source is background, not evidence:** `src-pg-replication-slots-view` was fetched for the slot-retention method, but its converted page does not carry the LSN columns, so the method cites the logical-decoding page and the slot-view archive is kept only as background. It is not cited by any job.
- **One search lane ran (native).** The Ollama lane was absent (no key) and the corpus lane was not needed; the queries are logged above.
- **User evidence is one source class so far** (the pgserver issue tracker). It shows users of the ancestor product hit start failures; it does not establish frequency or willingness to pay.
- **Most sources inform this note rather than target.yaml.** `cited_by` records target citations only; a source with an empty `cited_by` may still be the evidence behind a competitor profile here.
- **`used_in` stays empty in the source registry.** It is defined as lane numbers from the previous brief's lane pipeline, which this run does not have. Usage is recorded instead as source-id citations in `target.yaml` and in this note's Sources table; a lane number would be a false reference.

## Rejected options

- **Docker Postgres as a selected competitor**: it is a workflow, not a product, and it has no single documentation owner; it is discussed in Implications instead.
- **PGlite as selected**: no Python interface and single-connection; it cannot serve the buyer's job in this ecosystem.
- **A pricing comparison**: nothing charges money; a pricing table would be empty.

## Negative results

- Search for the market in general terms returned no relevant product: six queries, zero direct hits for Python embedded PostgreSQL. Recorded as a search-lane limitation.
- No download, star or revenue number was findable in the archived sources.
- No independent review of pgserver or embedded-postgres was found and archived.
- `pytest-postgresql.readthedocs.io` returned 404 on both `/en/latest/` and `/en/stable/`; its PyPI description carried the same content and was archived instead.

## Search lanes

Native lane (RustXNG) used; the Ollama lane was unavailable (no `OLLAMA_API_KEY` in the environment) and the corpus lane was not needed. Queries, verbatim:

| # | Query | Date | Hits | Relevant |
|---|---|---|---|---|
| 1 | embedded PostgreSQL Python library pip wheel local development testing | 2026-12-18 | 8 | 0 |
| 2 | pgserver python embedded postgres package | 2026-12-18 | 6 | 0 |
| 3 | pytest-postgresql plugin temporary postgres instance fixtures | 2026-12-18 | 6 | 0 |
| 4 | testcontainers postgresql python module docker | 2026-12-18 | 6 | 0 |
| 5 | PGlite embedded postgres wasm javascript | 2026-12-18 | 6 | 2 |
| 6 | pgserver github oscar embedded postgres python | 2026-12-18 | 5 | 0 |

Direct retrieval (not search): PyPI JSON API for pgserver, embedded-postgres, pytest-postgresql, testcontainers; project URLs from that metadata for the GitHub pages and docs sites; PostgreSQL official documentation reached by known URL.

## Citation discharge

**Claim: pgserver ships a PostgreSQL server inside a wheel, so a Python app has no system install.**

- Requirement: an embedded database convenience means the app is "wholly pip-installable" (source: src-pgserver-pypi, opening paragraph).
- Conditions: (1) server binaries are in the wheel; (2) the Python layer can initialise and run them.
- Discharge: (1) holds, "python binary wheels for multiple-plaforms with postgres binaries" (src-pgserver-pypi, bullet 1). (2) holds, "convenience python methods that handle db initialization and server process management" (same source, bullet 2; src-pgserver-github repeats it).
- Derivation: the user installs the package and gets a working server without a system PostgreSQL.
- Stop: the source says nothing about extension breadth beyond pgvector, nor about backup, upgrades or long-running operation.

**Claim: the container-based alternative cannot serve a machine without a container runtime.**

- Requirement: Testcontainers' own description is "throwaway instances of anything that can run in a Docker container" (source: src-testcontainers-pypi, Summary).
- Conditions: the product must actually start Postgres in a container.
- Discharge: "The snippet above will spin up a postgres database in a container" (src-testcontainers-pypi, Getting Started); the module page shows `PostgresContainer("postgres:16")` across languages (src-testcontainers-docs).
- Derivation: without Docker there is no container, so the alternative is unavailable exactly where the embedded product is needed.
- Stop: says nothing about performance differences or about Docker Desktop's availability on developer machines.

## Depth review

- **Weakest claim**: the capability-matrix cells marked `yes` for the target, which are read from the target's own README and HANDOFF.md, not executed in this pass. A README can overstate; the next stage measures them by running the product.
- **What would change it**: running the target's own test suite and each documented job, and finding a claimed capability missing or partial.
- **What was not checked**: user complaints, adoption figures, pricing in any adjacent form, the issue trackers of every competitor, and Windows behaviour of pytest-postgresql. Each is named above rather than silently omitted.
- **What was fixed after review**: the two sources that failed their first verbatim check (github license paragraph, pytest-postgresql template paragraph) were re-quoted from the stored markdown; the PGlite search lane was re-run after the first four queries returned only MDN noise.

## Argue against yourself

Three most important conclusions, and the strongest case against each:

1. *"The market is embedded Postgres for Python apps."* Strongest counter: maybe the buyer is just the test-suite developer, and pytest-postgresql plus Testcontainers are the real market. What I found: the target's own README sells desktop apps and notebooks as well as tests, and PGlite's existence shows the embedded-app framing is live elsewhere. I kept the framing but recorded reading 2 as a sub-job; a later pass with user evidence could overturn it.
2. *"The target leads on extensions and operations."* Strongest counter: the target's own HANDOFF lists open items (locale default, extension upgrades across wheels, Windows PITR), and a README is not a measurement. I marked matrix cells as documented, not proven, and the architecture work in this run will measure them.
3. *"The others are behind because they are simpler."* Strongest counter: simpler products may be more reliable, and pgserver/embedded-postgres have users while this fork is unreleased (PyPI publication pending per HANDOFF). I have no adoption evidence either way, so I recorded "who is winning" as unproven rather than assuming it.

## Market view: who does the job today with no software

- **The developer themselves**: installs PostgreSQL with Homebrew/apt, starts it, creates databases. Cost: unknown in hours; no archived measurement.
- **An in-house team**: runs a shared development database; the share of organisations doing this is unknown.
- **A managed service**: Neon, Supabase, RDS and similar host the database; they solve production, not "inside my process".
- **Outsourced**: no evidence found that anyone outsources this specific job.

The spend on this labour is the size of the opportunity, and it is `unknown` in this pass: no archived source prices it. That is a gap for the next research pass, not a reason to shrink the opportunity to the software budget.
