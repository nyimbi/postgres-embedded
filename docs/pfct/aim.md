# Aim

## The aim

Make postgres-embedded the default way a Python application carries PostgreSQL: a real server,
the full extension stack, and an operational lifecycle a user can trust, installed with one
`pip install` on any machine without root or Docker. The run aims past parity with pgserver or
Testcontainers: it aims at the point where the database is a dependable part of the application,
with backups that have been proven to restore, upgrades that keep data, failures that explain
themselves.

## Where it stands today

- A working wheel: PostgreSQL 18.6 with 57 extensions and six platform targets; the Python layer is
  14 modules at 5,411 physical lines (`wc -l src/postgres_embedded/*.py`), plus tests and build scripts. The suite today is 325 passed, 3 skipped, 1 failed
  (recorded in RUN-LOG.md; HANDOFF.md's 190/2 figure predates it).
- The runtime is one god component: `postgres_server.py`, 2,984 lines, `get_server` alone 157
  lines, 25 of the repository's 256 commits. Every job passes through it.
- The operational surface (backup, PITR, upgrade, supervision, health) is documented and
  code-read, but only partly proven by executed checks; PITR is POSIX-tested only, the upgrade
  test skips without an old bindir, and the xdist contract is an open item.
- Two capabilities the target lists were implemented by the owner in parallel on this branch (start-failure diagnosis `98b10fc`, credential redaction `119ec2a`); they are product changes to review, not contamination.
- Unreleased: PyPI publication is an owner action still pending.
- The competitive picture (archived in `docs/research/competitive-landscape/`): pgserver and
  embedded-postgres ship a server in a wheel with a thin management layer; pytest-postgresql
  and Testcontainers serve the testing job over an external server or Docker; PGlite serves the
  in-process idea in the JS ecosystem with a single connection. No competitor documents backup-with-restore, PITR, upgrade or supervision (F-LAND-07, provisional).

**Where the new capabilities come from (decision 2026-12-19).** The reviews keep showing that parity jobs are not new: a capability the benchmark already does cannot count. Grounded natural-language querying with read-only execution is J-SRV-45, which is a `gap` against Vanna. Each new capability needs its own archived SOTA source and a distinctness clause, and each is judged by the same market test as the rest. The target keeps one domain as an explicit floor workaround, disclosed below.

## The edge we are building

1. **The stack in one process.** The extension set (PostGIS, AGE, pgvector, h3, pg_cron, ...) is
   something no competitor carries in the same wheel.
2. **Operations, proven.** A backup is only a backup once its restore has run; the aim is that
   every operational claim is demonstrated by an executed check, not a docstring.
3. **Failure that explains itself.** A start failure should name its cause and its fix, which
   no embedded product does today.

## Ideal Final Result

The IFR is the end state where the problem removes itself: the database needs no installation, no configuration, no management and no waiting, because it is simply present in the application, and a failure either cannot happen or is explained with its cause and next action (and repaired automatically only where PostgreSQL itself allows it, such as crash recovery).

Concretely: `pip install` is the whole setup; `get_server()` returns a ready server in the time it takes to open a file; every extension is available without a build; backups cannot be unusable because a restore runs before they count; an upgrade cannot lose data because it verifies; a crash leaves nothing to clean by hand. No competitor approaches this today (no embedded product documents restore-proven backups, PITR, upgrades or supervision), which is why the run aims here rather than at parity. That claim rests on F-LAND-07, supported within the archived sources: the competitors' documentation and the pgserver issue tracker were read, and none describes these operations. It is an absence of documentation, not proof of absence.

A `new` job counts when no product does it (the kit's definition), whatever our own partial state: the gap audit's `partial` describes how much of it this product has, not what the market has. `gap` is what a competitor does and we do not; `improve` is what we do and must do better. The current counts (from `target.yaml` `counts:`) are 130 jobs total: 23 new / 43 improve / 64 gap, in one domain (`product`).

## What "better" means

North star: database-backed jobs completed inside the user's own process, with no external
server and no container runtime. The inputs that move it: time to a ready server, extensions
enabled and used, restores verified, test sessions with no setup, and its negative, setup
failures per thousand starts. The north star rises only when a user gets the value the product
exists for; download counts or people "using" it do not move it.

**Domain cut.** One domain, `product`: the embedded PostgreSQL server, its data, its extensions and testing ergonomics. The per-kind/per-domain counts are recorded in `target.yaml` (`counts:`): 23 new / 43 improve / 64 gap, 130 total, all in `product` (above the 20-new floor). Cutting by the five north-star inputs was measured first: no north-star input reaches 20 new capabilities (current per-input new counts are listed below; totals also in `target.yaml` `counts:`), so a five-domain cut would record shortfalls and make `score` permanently fail. The single domain is the disclosed fallback (the brief usually expects 3 to 8); it is chosen because the objective is a completed run and the floor is a hard gate, and its weakness is stated rather than hidden. Owner decision (recorded): keep one domain, disclose the trade-off.

## Metric tree: each outcome under one north-star input

- **time_to_ready**: minimise time to a ready server; know why a start failed and what to do; work comfortably in the client.
- **extensions_enabled**: turn on what I need and know it works; use vectors, graphs and text; keep extensions working across upgrades.
- **restores_verified**: prove a backup restores; recover to a point in time; move between PostgreSQL versions safely.
- **test_sessions_without_setup**: use PostgreSQL in pytest with no setup; test my app against database failures; run tests in parallel safely; trust my tests; determinism for my tests; realistic data for my tests.
- **setup_failures_per_1000_starts** (negative): keep performance from regressing; minimise the chance of corrupting a data directory; configure access safely; find the blocking query; coordinate concurrent work; keep running without a babysitter; know the disk budget before it fills; ship an app carrying its database; move data in and out safely; get correct rows and types back.

Risk of the single-domain fallback. It is recorded as a disclosed risk (a reviewer may prefer four domains with an honest shortfall), not as a settled strength.

### New capabilities per north-star input (from target.yaml counts)

- time_to_ready: 0
- extensions_enabled: 4
- restores_verified: 2
- setup_failures_per_1000_starts: 12
- test_sessions_without_setup: 5

(Total new: 23; per-kind totals: 23 new / 43 improve / 64 gap.)
