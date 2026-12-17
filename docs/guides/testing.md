# pytest fixtures

Installing the package registers a pytest plugin. There is nothing to import
and no `conftest.py` to write:

```python
def test_orders(pg_conn):
    pg_conn.execute("create table orders (id int)")
    pg_conn.execute("insert into orders values (1)")
    assert pg_conn.execute("select count(*) from orders").fetchone() == (1,)
```

| fixture | scope | what it is |
|---|---|---|
| `pg` | session | the `PostgresServer` |
| `pg_uri` | session | connection URI for the default database |
| `pg_database` | function | a branch of the template database, dropped afterwards |
| `pg_conn` | function | a DBAPI connection to that database, rolled back and closed |

One server per session; each test gets its own database, cloned from a
template in tens of milliseconds, so tests are isolated without paying for a
cluster start each time. `pg_conn` needs a driver (`[connect]`).

```
--pgdata=PATH           use this cluster instead of a temporary one
--pg-cleanup-mode=MODE  auto (default), stop, delete, none
--pg-config=K=V         a PostgreSQL setting applied at start; repeatable
--pg-extension=NAME     enable this extension once per session; repeatable
--pg-template-extension=NAME
                        install this extension into the template every
                        test database is cloned from; repeatable
--pg-port=PORT          TCP port for the session server
--pg-host=HOST          listen on HOST (TCP) as well as the Unix socket
--pg-dump-on-failure=DIR
                        write pg_dumpall output and the log tail when a test fails
--pg-migrations=DIR    apply migrate() to the template database, once per session
--pg-template-sql=PATH run SQL in the template after the migrations; a file or a
                        directory of *.sql; repeatable
```

`--pg-extension` adds whatever must be preloaded, so
`pytest --pg-extension=pgvector --pg-extension=pg_cron` is enough.
`--pg-template-extension` is the per-test form: with PostGIS, pgvector and h3
in the template, cloning a test database costs about 190 ms against 50 ms for
a clean one.

`--pg-migrations` and `--pg-template-sql` build the schema once per session, in
the template every test database is cloned from:

```console
$ pytest --pg-migrations=db/migrations --pg-template-sql=db/seed.sql
```

The template is dropped and rebuilt at each session start, so a persistent
`--pgdata` never serves an old schema. Each `pg_database` is a `branch()` of the
template.
