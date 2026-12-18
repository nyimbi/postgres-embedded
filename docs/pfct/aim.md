# Aim: how a reviewer starts this product and acts as each kind of user

## What this product is

`postgres-embedded` is a pip-installable PostgreSQL 18.6 server (57 extensions) plus a
Python layer that initialises, starts, stops, backs up, upgrades and supervises it. It is a
library first, a pytest plugin second and a CLI third. There is no web UI and no hosted
service, so "signing in" means opening a database connection, not a login page.

## Getting it running for a review

From the repository root:

```console
make                                  # only if src/postgres_embedded/pginstall is not populated; ~20 min
pytest tests/ -q                      # the full suite (HANDOFF.md records 190 passed, 2 skipped)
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

## Each kind of user, and how to act as them

| Actor | How to act as them | What they can do today |
|---|---|---|
| Developer embedding a database | `get_server()` / `isolated=True` / `cleanup_mode` | run SQL (`rows`, `execute`, `transaction`, `psql`), manage databases, backups, PITR, upgrades |
| Test-suite author | install the package, use the `pg`, `pg_uri`, `pg_database`, `pg_conn` fixtures | per-test database access with no server setup; parallel runs are an open item |
| Operator of a long-running server | `python -m postgres_embedded [pgdata] --check/--json/--ready-file` and `Server.health()/metrics()/supervise()` | health, disk, supervision loop, logs |
| Administrator | `create_user()`, `set_password()`, `add_hba_entry()`, `hba_lines()` | local roles and hba edits |
| Agent acting for a user | not available yet (target J-SRV-11: an MCP server) | nothing; an agent today shells out to psql |
| Application shipped with its database | `pip install postgres-embedded` in the app's environment | the app starts its own server; no system PostgreSQL needed |

There is no "sign in as an admin" flow to fake: role-based behaviour is tested by creating a
role and connecting with it:

```python
pg.create_user("app", password="...")
pg.get_dsn(user="app")   # or build a URI with that role
```

## Ground rules for a reviewer

- Use the bundled server from this checkout; do not install PostgreSQL or start a container.
- Treat the repository as read-only except for the PFCT artifact roots (`docs/pfct/`,
  `docs/plans/pfct/`, `docs/research/`).
- Do not use any production database; the local server this package starts is the substrate.
- Measure by doing the job (run the command, open the connection, read the result), never
  from the README alone.
- Where a job cannot be done, record what you tried and the exact failure, not a summary.

## Where the evidence lives

- `docs/pfct/catalog.md`: every job, its actor, its affordances and today's status.
- `docs/pfct/target.yaml`: what this run commits to, per domain, with benchmarks.
- `docs/pfct/architecture-inventory.yaml` and `docs/pfct/architecture.html`: the system as built.
- `docs/research/competitive-landscape/README.md` and `SYNTHESIS.md`: the market, archived.
- `docs/pfct/review.yaml`: the reviewers' verdicts (written only by reviewers).
