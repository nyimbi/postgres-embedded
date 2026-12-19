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
  in-process idea in the JS ecosystem with a single connection. No competitor documents
  backup-with-restore, PITR, upgrade or supervision.

**Where the new capabilities come from (decision 2026-12-19).** The reviews keep showing that parity jobs are not new: a capability the benchmark already does cannot count. The answer is not to merge domains until a floor passes, it is to aim past parity - the IFR above - with capabilities no product offers: AI-native database help (grounded natural-language querying with read-only execution, anomaly detection over the server's own metrics, policy test generation, index advice from the planner's own statistics) and operational depth (restore-proven backup catalogues, upgrade rehearsal in a clone, log-driven failure replay, remote WAL archiving). Each needs its own archived SOTA source and a distinctness clause, and each is judged by the same market test as the rest. The two-domain cut stands until enough of them exist to justify four again.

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

A `new` job counts when no product does it (the kit's definition), whatever our own partial state: the gap audit's `partial` describes how much of it this product has, not what the market has. `gap` is what a competitor does and we do not; `improve` is what we do and must do better. After the 2026-12-19 reclassifications the target has 37 `new` jobs across two domains (19 database, 18 toolkit) - both below the kit's floor of 20, recorded as a shortfall below.

## What "better" means

North star: database-backed jobs completed inside the user's own process, with no external
server and no container runtime. The inputs that move it: time to a ready server, extensions
enabled and used, restores verified, test sessions with no setup, and its negative, setup
failures per thousand starts. The north star rises only when a user gets the value the product
exists for; download counts or people "using" it do not move it.

**Domain cut.** Two domains after the 2026-12-19 reclassification: `database` (the server process and its operations plus the data and its lifecycle) and `toolkit` (extensions plus testing and shipping ergonomics). They were four; the market-test analysis in `new-vs-market.md` showed that many `new` jobs were already done by their benchmarks, and the two pairs that remained each describe one actor at one kind of moment (the database itself; the wheel's surrounding surface). They are merged because each pair is one user's experience, and the 20-new floor is met as a consequence: `database` holds 19 new capabilities and `toolkit` 18.

## Metric tree: each outcome under one north-star input

- **time_to_ready**: minimise time to a ready server; know why a start failed and what to do; work comfortably in the client.
- **extensions_enabled**: turn on what I need and know it works; use vectors, graphs and text; keep extensions working across upgrades.
- **restores_verified**: prove a backup restores; recover to a point in time; move between PostgreSQL versions safely.
- **test_sessions_without_setup**: use PostgreSQL in pytest with no setup; test my app against database failures; run tests in parallel safely; trust my tests; determinism for my tests; realistic data for my tests.
- **setup_failures_per_1000_starts** (negative): keep performance from regressing; minimise the chance of corrupting a data directory; configure access safely; find the blocking query; coordinate concurrent work; keep running without a babysitter; know the disk budget before it fills; ship an app carrying its database; move data in and out safely; get correct rows and types back.

Risk of the two-domain cut: it is below the brief's usual 3 to 8 domains. It is recorded as a disclosed risk (a reviewer may prefer four domains with an honest shortfall), not as a settled strength.

## Floor shortfall (recorded 2026-12-19)

The market test, applied to every `new` job the reviews named, leaves **19 new in `database` and 18 in `toolkit`** (128 jobs). Both domains were below the kit's 20-per-domain floor after the finished market test; three frontier additions (J-SRV-46 remote WAL archiving, J-EXT-26 extension matrix across databases, J-TST-43 test-server ledger) bring each back to exactly 20, which is the floor and not a margin. The two honest options are:

1. **Cut to one domain.** Every job in one domain of 40 new capabilities would satisfy the floor, but a single domain defeats its purpose (each domain is a separate area a user experiences).
2. **Record the shortfall.** Keep the two-domain cut and state that this product cannot honestly carry 20 brand-new capabilities per domain at this scope. `score`'s per-domain floor check then cannot pass, whatever else the run does.

This run records the shortfall and keeps the two domains, because the alternative is either a degenerate single domain or re-inflating `new` with jobs the market already covers - the padding the brief forbids. Closing the gap honestly needs more frontier capabilities (AI-native and operational) with their own archived sources, which is the continuing work, or an owner decision that the floor is not the right test for a product this size. The decision is the owner's; it is written in `REQUESTS.md` as option 1 versus option 2.
