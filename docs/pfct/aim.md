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
  lines, 25 of the repository's 240 commits. Every job passes through it.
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

**Domain cut.** Two domains after the 2026-12-19 reclassification: `database` (the server process and its operations plus the data and its lifecycle) and `toolkit` (extensions plus testing and shipping ergonomics). They were four; the foundation-review analysis in `new-vs-market.md` showed 18 `new` jobs whose benchmarks already do the job, and reclassifying them left three of four domains under the 20-new floor. The brief's remedy for a too-small domain is to merge it, so `database` now holds 24 new capabilities and `toolkit` 25.

Why the job counts are uneven: the pytest-no-setup outcome carries the most jobs because it is the largest documented user segment (every Python test suite) and the place where one integration multiplies into many small jobs (Django, SQLAlchemy, Alembic, FastAPI, xdist, ...). The highest-opportunity outcomes carry fewer, larger jobs, and are weighted by priority (P0) instead of count. That is a deliberate choice, not an accident: a backup-restore drill is one job with a long acceptance line where a framework recipe is short and cheap. If user evidence later says the operations buyer dominates, the weight moves.

The opportunity ranking (importance vs satisfaction, inferred, in `catalog.md`): the highest
opportunities are proving a backup restores, recovering to a point in time, knowing why a start
failed, and keeping extensions working across upgrades.

## Budgets (provisional until measured in step 3)

| Surface | Budget |
|---|---|
| cold start (empty cluster, first `get_server`) | p95 <= 5 s on a developer laptop |
| warm start (existing pgdata) | p95 <= 2 s |
| `rows()` on 10,000 rows | p95 <= 300 ms |
| connection acquire | p95 <= 50 ms |
| backup plus verify, 100 MB database | <= 30 s |
| PITR drill, 100 MB database | <= 60 s |
| idle wrapper RSS | <= 100 MB |

These are design targets, not measurements; step 3 turns each into an executed check or records why it cannot be measured here.

## Assumptions and how they are tested

See `catalog.md` A1-A4: no-Docker value, extension breadth as differentiator, operator and
tester as the same buyer, and pip-only distribution. Each has a test in the table and a
consequence if wrong. None is settled by this run's evidence alone.

## How this aim follows the owner's judgement file

The judgement file's lessons were read before aiming.

- **Lesson 1 (quota padding surfaces).** Departed from in shape: the target keeps at least 20 new jobs in each domain because the brief sets that floor, not because 20 is the right number (data currently carries the most). Mitigation: every new job has a distinctness clause naming its nearest sibling, duplicates the reviewers found were merged, and the reviewers judge whether any remains padding. This is a departure, not a compliance.
- **Lesson 2 (template fields are defects).** Partly departed from: the catalog's target rows are generated from target.yaml (outcome and measure columns), which is templating by construction. The hand-authored fields are the job, trigger, done, edge and benchmark texts. The generated columns are declared as such rather than passed off as judgement.
- **Lesson 4 (benchmarks must show doing/not-doing in the extract).** Followed: each benchmark names one product or the concrete incumbent, and its claim is checked against the archived extract.
- **Lesson 5 (the SOTA source must contain the method).** Followed where possible: methods were re-pointed to the pages that document them or reworded to the source's vocabulary, with composed parts labelled as this run's design. Some sources still support the concept but not every word; those are the remaining review items.

## What this run will not do

Documented in `catalog.md` Non-goals: TLS build, musllinux, split wheels, a web UI or hosted
service, multi-node clustering, an async facade, and PyPI publication itself (an owner action).

---

## For reviewers: getting it running and acting as each kind of user

### Getting it running

From the repository root:

```console
make                                  # only if src/postgres_embedded/pginstall is not populated; ~20 min
pytest tests/ -q                      # the full suite (today 325 passed, 3 skipped, 1 failed - RUN-LOG.md)
python -m postgres_embedded --check   # CLI smoke: starts a server, checks it, stops it
```

A quick interactive session, the way a developer uses it:

```python
import postgres_embedded
with postgres_embedded.get_server() as pg:
    print(pg.get_uri())
    print(pg.rows("select version() as v"))
```

The server listens on a Unix socket by default and uses trust authentication for the local
user. `pg.get_uri()` prints the connection string a reviewer (or their tooling) can use.

### Acting as each kind of user

| Actor | How to act as them | What they can do today |
|---|---|---|
| Developer embedding a database | `get_server()` / `isolated=True` / `cleanup_mode` | run SQL (`rows`, `execute`, `transaction`, `psql`), manage databases, backups, PITR, upgrades |
| Test-suite author | install the package, use the `pg`, `pg_uri`, `pg_database`, `pg_conn` fixtures | per-test database access with no server setup; parallel runs are an open item |
| Operator of a long-running server | `python -m postgres_embedded [pgdata] --check/--json/--ready-file` and `Server.health()/metrics()/supervise()` | health, disk, supervision loop, logs |
| Administrator | `create_user()`, `set_password()`, `add_hba_entry()`, `hba_lines()` | local roles and hba edits |
| Application shipped with its database | `pip install postgres-embedded` in the app's environment | the app starts its own server; no system PostgreSQL needed |

There is no "sign in as an admin" flow to fake: role-based behaviour is tested by creating a
role and connecting with it (`pg.create_user("app", password=...)`, then a DSN or URI with that
role).

### Ground rules for a reviewer

- Use the bundled server from this checkout; do not install PostgreSQL or start a container.
- Treat the repository as read-only except for the PFCT artifact roots (`docs/pfct/`,
  `docs/plans/pfct/`, `docs/research/`).
- Do not use any production database; the local server this package starts is the substrate.
- Measure by doing the job (run the command, open the connection, read the result), never from
  the README alone.
- Where a job cannot be done, record what you tried and the exact failure, not a summary.

### Where the evidence lives

- `docs/pfct/catalog.md`: every job, its actor, its affordances and today's status.
- `docs/pfct/target.yaml`: what this run commits to, per domain, with benchmarks.
- `docs/pfct/architecture-inventory.yaml` and `docs/pfct/architecture.html`: the system as built.
- `docs/research/competitive-landscape/README.md` and `SYNTHESIS.md`: the market, archived.
- `docs/pfct/review.yaml`: the reviewers' verdicts (written only by reviewers).
