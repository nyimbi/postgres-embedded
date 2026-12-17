# Running SQL

There are four ways in, with different costs:

| method | needs a driver | returns | cost per call | on SQL error |
|---|---|---|---|---|
| `pg.psql(sql)` | no | psql's text output | ~9 ms (spawns psql) | **carries on and returns normally**, unless `on_error_stop=True` |
| `pg.rows(sql)` | no | `list[dict]` via `json_agg` | ~9 ms | raises |
| `pg.execute(sql, params)` | yes (`[connect]`) | `list[dict]` | one round trip on a cached connection | raises |
| `pg.connect()` / `pg.transaction()` | yes | a DBAPI connection / cursor | yours to manage | driver semantics |

Note the `psql()` row: psql reports a failing statement on
stderr and exits 0, so `pg.psql("insert into missing_table ...")` returns
without error. Pass `on_error_stop=True` for anything that must succeed, or use
`execute()`.

```python
pg.psql("select 1", database="app", tuples_only=True, on_error_stop=True)
pg.rows("select id, name from t where id > :'min'", variables={"min": "10"})
pg.execute("insert into t values (%s, %s)", (1, "a"))
with pg.transaction() as cur:          # commits, or rolls back on exception
    cur.execute("insert into t values (%s, %s)", (2, "b"))
```

`rows()` aggregates the result to JSON on the server, so a column type without
a JSON cast (AGE's `agtype`, for one) fails there; use `execute()` or
`cypher()` for those. The cached connection behind `execute()` belongs to the
process that opened it and is refused in a forked child, because closing an
inherited socket there would end the parent's session.

Everything else on the server object:

```python
pg.get_uri(database="app")         # postgresql://...
pg.get_uri(driver="psycopg2")      # postgresql+psycopg2://..., for SQLAlchemy
pg.get_dsn()                       # libpq key=value form
pg.env()                           # PGHOST, PGPORT, PGUSER, ... for psql, alembic, Django
pg.info()                          # version, port, socket, pid, databases
pg.get_pid()
pg.start(); pg.stop(); pg.restart(); pg.reload()

pg.create_database("app"); pg.drop_database("app"); pg.database_exists("app")
with pg.new_database() as db:      # a uniquely named database, dropped afterwards
    db.name, db.uri, db.connect(), db.psql("...")

pg.dump("app.dump", database="app")       # bundled pg_dump, custom format
pg.restore("app.dump", database="app")    # pg_restore, or psql for a .sql file
pg.dump("app.d", database="app", format="directory", jobs=4)   # parallel dump
pg.restore("app.d", database="copy", jobs=4)                    # parallel restore
pg.dump_sql(schema_only=True)             # a dump as a string
pg.load_sql(sql); pg.execute_file("seed.sql")
pg.dumpall("cluster.sql")                 # every database plus roles

pg.metrics()                              # Prometheus exposition text
pg.log_text(); pg.log_tail(50); pg.log_path
```

Database names and settings are quoted and validated rather than interpolated,
so a name containing a quote or a semicolon is a name, not SQL.
`postgres_embedded.list_servers()` returns the servers open in this process.

Every bundled executable is also callable from Python:
`postgres_embedded.pg_dump([...])`, `postgres_embedded.psql([...])`,
`postgres_embedded.pg_isready([...])` and so on, one function per file in
`pginstall/bin`.
