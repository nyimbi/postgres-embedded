# Synthesis: embedded PostgreSQL for developers

Audit trail: `README.md` in this folder (queries, sources, PRISMA, depth review). Claims: `docs/research/findings.yaml`. Date: 2026-12-18.

## Executive synthesis

A developer who needs real PostgreSQL inside their own machine has four documented ways to get it: a bundled-server Python wheel (pgserver, embedded-postgres), a pytest plugin over an installed server (pytest-postgresql), a Docker container (Testcontainers), or a WASM build in the JS ecosystem (PGlite). Only the bundled-server route removes both the system install and the container runtime, and the two products on it are young, thin on operations, and one of them stalled at PostgreSQL 16.2 for two years. The open ground is not "ship a server": it is everything after the server starts, meaning backups that restore, upgrades that keep data, supervision, health, extension management and multi-process lifecycle.

## Problem framing

The job is "give my application its own PostgreSQL". The pain is environmental: a developer machine without root, a CI runner without Docker, a colleague whose Postgres version differs, a test suite that needs a real planner and real extensions rather than SQLite. The alternatives each fail one condition: system PostgreSQL fails the "no install" condition, Docker fails the "no runtime" condition, pytest-postgresql fails the "ships the server" condition, PGlite fails the "Python and multi-connection" condition. The product's reason to exist is the intersection of those conditions, and its value grows with how much of the surrounding database lifecycle it owns.

## Historical context and evolution

The lineage is documented in the sources: pgserver (Oscar Moll) built on michelp's postgresql-wheel and stopped at PostgreSQL 16.2 in mid-2024; embedded-postgres forked it on 2026-09-07 to track current PostgreSQL with contrib modules; this target forked embedded-postgres in turn and added a 57-extension build plus operational features. In parallel, PGlite took the opposite architectural route, compiling PostgreSQL to WASM with single-user mode instead of shipping native binaries, and Testcontainers standardised the container route across six languages. The field's direction is clear: bring the database into the developer's process, and the contested question is how much server behaviour a library should own.

## Theoretical underpinnings

An embedded database is a packaging and lifecycle problem over a process, with these invariants:

- **Resource identity**: one data directory maps to at most one running postmaster; achieved by a lock file (`postmaster.pid`), so any wrapper must be refcounted across processes or it will double-start or double-stop. A reference count is a shared counter over a lock, and its correctness condition is that the last releaser, not the first, stops the server.
- **Crash safety**: the database's own WAL makes an unclean stop recoverable, so the wrapper's obligation is to never delete a live directory and to let recovery run at start.
- **Extension closure**: an extension is a set of shared objects, SQL scripts and control files; "installed" is a filesystem fact, "enabled" a per-database `CREATE EXTENSION` fact. A product that ships scripts but prunes them (the target's `PRUNE_MODE=upgradable` tradeoff) trades upgrade paths for download size, which is a configuration invariant, not a detail.
- **Backup authority**: a backup is only a backup if its restore is executed; `pg_dump` + restore and basebackup + WAL replay are different proofs with different guarantees (logical vs physical).
- **Measurement under load**: startup time is a distribution, not a constant, so any "fast" claim needs a stated cardinality and a percentile. Cost identity for a cold start: `t_start = t_initdb + t_postmaster + t_ready_poll`, and since `t_initdb` dominates, `t_start ≈ t_initdb`, so a cached template cluster trades disk for time (an amortisation, not a speedup); a "fast" claim is `p95(t_start) <= budget` at a stated data size.

## SOTA synthesis

State of the art, job by job, from the archived sources:

- **Bundle and deliver**: current PostgreSQL as one wheel per platform with contrib (embedded-postgres, 18.6, six targets, 11-17 MB) is the documented benchmark; the target claims a 57-extension set on the same shape, with PostGIS, AGE, pgvector, h3, pg_cron.
- **Lifecycle**: refcounted cross-process cleanup (pgserver/embedded-postgres) is the documented method; the target extends it with isolation modes, a supervisor loop and health metrics.
- **Testing ergonomics**: template-database cloning per test (pytest-postgresql) is the documented speed technique; the target offers pytest fixtures with the same idea.
- **In-process engine**: PGlite's WASM single-user design is the current best in the JS ecosystem, limited by single-connection operation.
- **Operations**: no competitor documents backup-with-restore, PITR, major upgrade or supervision; the target is alone there according to the archived sources, which is a claim to verify by execution, not a trophy.

## Contested and open questions

- Is single-connection WASM (PGlite) a viable long-term route for Python too, or does a process server remain necessary? Open: no Python WASM PostgreSQL was archived.
- How much adoption do pgserver and embedded-postgres have? Unproven: no numbers archived.
- Does the buyer want one big wheel or split extension wheels? The target's HANDOFF records this as deferred; no source prices it.
- What do users actually complain about? Partly researched: the pgserver issue tracker was archived in a second pass (start failures on macOS 14 and unprivileged RHEL 9, a vector extension that does not create), but no forum or Stack Overflow sample exists yet.
- Which is the right default locale? The target's own HANDOFF calls it an open product decision with silent index-invalidation risk.

## Implications for design

- The extension set is the target's widest moat in the documented comparison, so its upgrade path across wheels must be tested (`ALTER EXTENSION ... UPDATE` after a wheel upgrade is listed as untested in HANDOFF).
- The operations surface (backup, PITR, upgrade, supervision, health) is unclaimed by competitors, which argues for making it provable (restore executed in tests, upgrade executed across bundled versions) rather than merely exposed.
- Multi-process safety is table stakes among the bundled-server products; it deserves an executed test with two processes, not a docstring.
- The Docker comparison should be stated honestly in user terms: it is the alternative on machines that have a runtime, and the product's edge is where it is absent.
- The Windows story is a documented differentiator (wheels on all three families) but PITR is POSIX-tested only; a design claim that cannot run on Windows must say so where users read it.

## Gaps and next research

- User evidence: issue trackers, forum threads and reviews for each competitor, to establish pain rather than infer it.
- Adoption figures (downloads, stars, dependent packages) for ranking.
- Pricing in adjacent forms (support, hosted CI databases) to size the labour being replaced.
- A Python WASM PostgreSQL search, to test the PGlite route in this ecosystem.
- Extension-level comparison: which extensions each competitor ships, read from their build manifests, not their READMEs.
- A measured startup and teardown benchmark of every route at a stated dataset size, since all speed claims here are currently qualitative.
