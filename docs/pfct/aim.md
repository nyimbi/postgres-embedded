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
  lines, 25 of the repository's 242 commits. Every job passes through it.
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

A `new` job counts only when no product does it (the kit's definition); `improve` covers what exists in some form, including the gap audit's `partial`. After the 2026-12-19 reclassification the target has 49 `new` jobs across two domains, each above the floor of 20; `gap` covers what a competitor does and we do not, `improve` what we already do.

## What "better" means

North star: database-backed jobs completed inside the user's own process, with no external
server and no container runtime. The inputs that move it: time to a ready server, extensions
enabled and used, restores verified, test sessions with no setup, and its negative, setup
failures per thousand starts. The north star rises only when a user gets the value the product
exists for; download counts or people "using" it do not move it.

**Domain cut.** Two domains after the 2026-12-19 reclassification: `database` (the server process and its operations plus the data and its lifecycle) and `toolkit` (extensions plus testing and shipping ergonomics). They were four; the market-test analysis in `new-vs-market.md` showed that many `new` jobs were already done by their benchmarks, and the two pairs that remained each describe one actor at one kind of moment (the database itself; the wheel's surrounding surface). They are merged because each pair is one user's experience, and the 20-new floor is met as a consequence: `database` holds 24 new capabilities and `toolkit` 25.
