# Quick start

This page takes you from an installed wheel to a working database, a schema,
tests and a shell. Install first (see [Install](install.md)), then check that
the machine can run the server:

```bash
python -m postgres_embedded --doctor
```

Every line should read `OK` or `WARN`; a `FAIL` line comes with a hint.

## A database in five lines

```python
import postgres_embedded

with postgres_embedded.get_server() as pg:          # throwaway: deleted on exit
    pg.psql("create table notes (id int primary key, body text)")
    pg.copy_in("notes", [(1, "first"), (2, None)])
    print(pg.rows("select * from notes order by id"))
# [{'id': 1, 'body': 'first'}, {'id': 2, 'body': None}]
```

No driver is involved: `psql()`, `rows()` and `copy_in()` use the bundled
psql. A failing statement raises `PsqlError` with PostgreSQL's message.

## Keep the data

Give a directory and the cluster survives the process. It is created on first
use and stopped, not deleted, on exit:

```python
with postgres_embedded.get_server("/var/lib/myapp/pgdata") as pg:
    ...
```

## Add a schema with migrations

Put numbered SQL files in a directory:

```text
migrations/
  001_notes.sql      create table notes (id int primary key, body text);
  002_tags.sql       alter table notes add column tags text[];
```

```python
applied = pg.migrate("migrations")      # ['001_notes.sql', '002_tags.sql']
pg.migrate("migrations")                # [] : each file runs once
```

Each file runs in its own transaction. Editing a file that has already run
raises `MigrationError`.

## Use your usual driver or ORM

```python
import sqlalchemy
engine = sqlalchemy.create_engine(pg.get_uri(driver="psycopg2"))

import psycopg
with psycopg.connect(pg.get_uri()) as conn:
    conn.execute("select 1")
```

Django, FastAPI and Alembic setups are in [Framework recipes](../guides/recipes.md).

## Test against it

The pytest plugin loads automatically. Each test gets its own database,
copied from a template that holds your schema:

```python
def test_notes(pg_database):
    pg_database.psql("insert into notes values (1, 'x')")
    assert pg_database.psql("select count(*) from notes", tuples_only=True).strip() == "1"
```

```bash
pytest --pg-migrations=migrations
```

For faster throwaway test clusters, pass `profile="test"` to `get_server()`;
it turns durability off. See [pytest fixtures](../guides/testing.md).

## Open a shell

```bash
python -m postgres_embedded --shell
```

This starts a throwaway server and opens psql on it (with line editing and
history on Linux and macOS). The server goes away when you quit psql.

## Next

- [Server lifecycle](../concepts/lifecycle.md): what is shared, what is
  deleted, and when.
- [Running SQL](../concepts/running-sql.md): `psql`, `rows`, `execute` and
  their costs.
- [Running for a long time](../guides/production.md): backups, health checks
  and upgrades.
