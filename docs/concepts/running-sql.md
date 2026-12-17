# Running SQL

There are four ways in, with different costs:

| method | needs a driver | returns | cost per call | on SQL error |
|---|---|---|---|---|
| `pg.psql(sql)` | no | psql's text output | ~9 ms (spawns psql) | raises `PsqlError` (`on_error_stop=False` carries on) |
| `pg.rows(sql)` | no | `list[dict]` via `json_agg` | ~9 ms | raises |
| `pg.execute(sql, params)` | yes (`[connect]`) | `list[dict]` | one round trip on a cached connection | raises |
| `pg.connect()` / `pg.transaction()` | yes | a DBAPI connection / cursor | yours to manage | driver semantics |

`psql()` runs with `ON_ERROR_STOP` on, so a failing statement raises
`PsqlError`. It subclasses both `EmbeddedPostgresError` and
`subprocess.CalledProcessError`, so an existing `except CalledProcessError` still
catches it. `str(error)` holds psql's message (`relation "missing" does not
exist`) but never the command line, which carries the URI and may carry the
password. `on_error_stop=False` restores the old behaviour: psql reports the
error on stderr, carries on and exits 0. `check=False` never raises and returns
stdout. `psql()` always talks UTF-8, so non-ASCII SQL works on Windows too.

```python
try:
    pg.psql("select * from missing")
except postgres_embedded.PsqlError as error:
    print(error)                  # relation "missing" does not exist ...

pg.psql("select 1", database="app", tuples_only=True)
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

On Windows the server log is `<pgdata parent>/<pgdata name>.server.log`, beside
the data directory, not `pgdata/log`. Crash recovery fsyncs every file in
pgdata, and an open log file there stalled every start for 30 s.

Database names and settings are quoted and validated rather than interpolated,
so a name containing a quote or a semicolon is a name, not SQL.
`postgres_embedded.list_servers()` returns the servers open in this process.

Every bundled executable is also callable from Python:
`postgres_embedded.pg_dump([...])`, `postgres_embedded.psql([...])`,
`postgres_embedded.pg_isready([...])` and so on, one function per file in
`pginstall/bin`.

## Migrations

```python
pg.migrate("db/migrations")                  # applies pending *.sql files, returns their names
pg.migrate("db/migrations", dry_run=True)    # returns the pending names, applies nothing
```

Files run in name order, so zero-pad the names (`001_init.sql`,
`002_users.sql`). Each file runs once, in its own transaction, together with
its row in the tracking table `schema_migrations` (name, sha256, applied_at);
`table=` renames it and `database=` picks the target. Several processes can
migrate at once: an advisory lock and a re-check inside the transaction keep
each file to one application.

A file whose content changed after it was applied raises `MigrationError`
before anything runs. A failing file raises `PsqlError`: earlier files stay
applied and the failing one is rolled back. Files must not contain `BEGIN`,
`COMMIT` or `CONCURRENTLY` statements, because each file already runs in its own
transaction.

## Branching a database

```python
copy = pg.branch("feature_x", source="app")                          # a copy of app
pg.branch("feature_x", source="app", replace=True, terminate=True)   # overwrite it
```

`branch()` creates database `name` as a copy of `source`. With `method="auto"`
(the default) it clones the files when the source is at least 64 MB and the
platform offers cloning: APFS on macOS, and `copy_file_range` with block sharing
on btrfs and XFS on Linux. Otherwise, and when a clone fails at run time, it
uses the normal `WAL_LOG` copy. `method="clone"` insists and raises `ValueError`
where cloning is not offered, such as Windows; `method="wal_log"` never clones.
Measured: a 138 MB database took 774 ms with `WAL_LOG` and 438 ms cloned (55 ms
right after a checkpoint).

Other sessions connected to `source` block the copy. Without `terminate=True`
it raises `ValueError` naming them by pid and application name; with
`terminate=True` it ends them. The package's own cached `execute()` connection
is closed automatically. An existing `name` raises `ValueError` unless
`replace=True`. `new_database(template=...)` uses `branch()` for any template
other than `template0`.

## Loading and exporting data

No driver is needed for any of these:

```python
pg.copy_in("items", [(1, "a"), (2, "b")], columns=["id", "name"])   # returns 2
pg.copy_in(("app", "items"), [{"id": 3, "name": "c"}])              # dict keys name the columns
pg.copy_in("items", "items.csv")                                    # CSV header names the columns
pg.copy_in("items", frame)                                          # pandas or polars DataFrame

csv_text = pg.copy_out("select * from items")                       # CSV, header included
frame = pg.df("select * from items", library="polars")              # or "pandas" (default), "arrow"
```

`table` is SQL text (`"items"`, `"app.items"`, `'s."Mixed Case"'`) or a
`(schema, table)` tuple, which is quoted for you. `None` loads as NULL and `""`
as an empty string; NaN and null in a DataFrame load as NULL. The rows go through
psql's `\copy` from a temporary file, so the server never opens a path itself,
and the input is held in memory.

`df()` infers types from the CSV, which is lossy: `'007'` becomes `7`. Use
`execute()` when exact types matter. A missing library raises `ImportError`
naming it.

## Restore options

```python
pg.restore("app.dump", database="app", single_transaction=True)     # all or nothing
pg.restore("app.dump", database="copy", no_owner=True)              # objects owned by you
```

`single_transaction=True` makes the restore all or nothing (`pg_restore
--single-transaction`, or `BEGIN` and `COMMIT` around a `.sql` dump). It cannot
be combined with `jobs>1` (`ValueError`). `no_owner=True` skips ownership and
privilege commands (`--no-owner --no-privileges`), so a dump from a server with
other roles restores with every object owned by the connecting user. It is not
available for `.sql` dumps (`ValueError`). Without `single_transaction`,
`pg_restore` carries on past errors and raises at the end.
