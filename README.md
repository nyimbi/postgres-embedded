# postgres-embedded

A real PostgreSQL 19.0 server, installed with pip. The wheel carries the
server, the client tools, contrib, PostGIS, pgRouting, h3, pgvector, Apache AGE,
pg_cron and the rest of a 57-extension set, already compiled. A small Python
layer runs `initdb`, starts the server, hands you a connection URI, and covers
what a long-running deployment needs: backups that are proven to restore,
point-in-time recovery, major-version upgrades and a supervisor loop.

It needs no system PostgreSQL, no Docker, no root access and no compiler on
the target machine.

```python
import postgres_embedded

with postgres_embedded.get_server() as pg:          # initdb + start, in a temp dir
    pg.create_extension("postgis")
    print(pg.rows("select postgis_full_version() as v")[0]["v"])
    print(pg.get_uri())                              # postgresql://postgres:@/postgres?host=/...
# stopped and deleted here
```

**Use it for** test suites that need the real database rather than SQLite or a
mock, desktop and CLI applications that ship their own database, notebooks and
local RAG pipelines (pgvector, full-text search and a graph in one process
tree), and small single-node services where a container runtime is unwanted.

**Do not use it for** a database other hosts reach over an untrusted network
(this build has no TLS), or as a substitute for a managed or replicated
PostgreSQL in production.

Machine-readable summary for coding agents: [`llms.txt`](llms.txt).

## Contents

- [Install](#install)
- [Quick start](#quick-start)
- [How the server lifecycle works](#how-the-server-lifecycle-works)
- [Running SQL](#running-sql)
- [Framework recipes](#framework-recipes)
- [pytest fixtures](#pytest-fixtures)
- [Command line](#command-line)
- [Server settings](#server-settings)
- [Authentication and network exposure](#authentication-and-network-exposure)
- [Extensions](#extensions)
- [Vector search, documents and graphs](#vector-search-documents-and-graphs)
- [Running for a long time](#running-for-a-long-time)
- [Housekeeping and troubleshooting](#housekeeping-and-troubleshooting)
- [Limitations](#limitations)
- [Versioning and releases](#versioning-and-releases)
- [Building and developing](#building-and-developing)
- [Provenance and licence](#provenance-and-licence)

## Install

PyPI publication is pending (see [Versioning and releases](#versioning-and-releases)).
Until then, download the wheel for your platform from
[GitHub Releases](https://github.com/nyimbi/postgres-embedded/releases):

```console
pip install postgres_embedded-18.6.4-py3-none-macosx_11_0_arm64.whl
```

One wheel per platform, tagged `py3-none-<platform>`, so it works on every
CPython from 3.9 up without a per-version build.

| Platform | Wheel tag | Minimum OS | Download | Installed | CI coverage |
|---|---|---|---|---|---|
| Linux x86_64 | `manylinux_2_28_x86_64` | glibc 2.28 | 25.4 MB | 75 MB | full suite |
| Linux aarch64 | `manylinux_2_28_aarch64` | glibc 2.28 | 24.7 MB | 96 MB | full suite |
| Linux armv7l | `manylinux_2_31_armv7l` | glibc 2.31 | 23.0 MB | 64 MB | smoke test only; bundles PostgreSQL 18.6 |
| macOS arm64 | `macosx_11_0_arm64` | macOS 11 | 21.9 MB | 71 MB | full suite, plus a real 17 to 18 upgrade |
| macOS x86_64 | `macosx_11_0_x86_64` | macOS 11 | 23.2 MB | 69 MB | full suite |
| Windows AMD64 | `win_amd64` | 64-bit Windows | 32.4 MB | 98 MB | full suite |

Download sizes are the v18.6.3 release assets (PostgreSQL 18.6); CI prints the
19.0 numbers per platform. The armv7l wheel is the exception to the 19.0
migration: 32-bit ARM keeps PostgreSQL 18.6, so that wheel carries 57
extensions rather than 58. Installed sizes are what CI
measured in a fresh venv, which is what an image layer costs. The Linux tags
name the manylinux image each wheel was built in, so pip refuses a wheel on an
older glibc instead of installing one that fails when the server loads. Alpine
and other musl systems are not supported; use a glibc base image.

Runtime dependencies are `fasteners`, `platformdirs` and `psutil`. Two extras
exist:

- `[connect]` adds psycopg 3, for `pg.connect()`, `pg.execute()` and the
  `pg_conn` fixture (psycopg2 works too if it is already installed);
- `[test]` adds pytest, pytest-timeout, psycopg2, SQLAlchemy and
  sqlalchemy-utils, for this repository's own suite.

### Installing from git

Installing from git works:

```bash
pip install "git+https://github.com/nyimbi/postgres-embedded@main"
```

The binaries (`src/postgres_embedded/pginstall/`, about 90 MB and different per
platform) are a build artifact that git does not hold. When pip builds the
package from a tree without them, the build downloads the release wheel for your
platform from GitHub Releases, checks every file against that wheel's `RECORD`,
and unpacks `pginstall` into the install. It takes a few seconds on a normal
connection. The version in `pyproject.toml` names the release whose binaries are
fetched. When that release does not exist yet (a branch ahead of the last
release), the newest release is used if its PostgreSQL version (for example
18.6) matches, and the build fails otherwise. Tags from 18.6.5 on can be pinned
(`@v18.6.5`); older tags predate this and still install the Python layer alone.

Two environment variables change this:

- `POSTGRES_EMBEDDED_BINARIES_URL` names the wheel to take the binaries from: an
  `https://` URL, a `file://` URL or a path. Use it for a mirror or an offline
  install.
- `POSTGRES_EMBEDDED_NO_FETCH=1` builds the Python layer alone. `get_server()`
  then raises `NotBuiltError` until you run `make` in `pgbuild/` (see
  [Building and developing](#building-and-developing)).

There are prebuilt binaries for the six platforms in the table above. Anywhere
else the build stops with a message that names both variables, rather than
installing a package that cannot start a server.


## Choosing PostgreSQL 18 or 19

The build picks a line automatically, and an explicit choice overrides it:

| Situation | Bundled |
|---|---|
| 32-bit ARM (`armv7l`) | PostgreSQL 18.6 |
| every other platform | PostgreSQL 19.0 |

`version_choice()` reports what a wheel carries and why:

```python
>>> postgres_embedded.version_choice()
{'postgres_version': '19.0', 'major': '19', 'requested': 'auto', 'machine': 'arm64',
 'reason': 'PostgreSQL 19.0: the default for 64-bit platforms.',
 'alternative': 'For the 18 line, install an 18 wheel (pip install "postgres-embedded==18.6.*") ...'}
```

To choose explicitly:

- **Building from source**: `make PG_MAJOR=18` or `PG_MAJOR=19` (the extensions follow: AGE and rum use different refs per major). `make -C pgbuild print-versions` shows the result.
- **Installing**: pick the release of that line, `pip install "postgres-embedded==18.6.*"` or `"==19.0.*"`.
- **Installing from git**: `POSTGRES_EMBEDDED_PG_MAJOR=18` (a major) or `=18.6.3` (an exact release) picks which release's binaries are fetched for your platform. `POSTGRES_EMBEDDED_BINARIES_URL` still wins over both.

## Quick start

A throwaway cluster, created under the system temp directory and deleted when
the block exits:

```python
with postgres_embedded.get_server() as pg:
    ...
```

A persistent cluster, created on first use and stopped (not deleted) on exit:

```python
with postgres_embedded.get_server("/var/lib/myapp/pgdata") as pg:
    ...
```

Talk to it with whatever you already use:

```python
import sqlalchemy
engine = sqlalchemy.create_engine(pg.get_uri(driver="psycopg2"))

import psycopg
with psycopg.connect(pg.get_uri()) as conn:
    conn.execute("select 1")
```

Or without a driver at all:

```python
pg.psql("create table t (id int, name text)")
pg.rows("select * from t")                 # [{'id': 1, 'name': 'a'}, ...]
```

## How the server lifecycle works

### One shared throwaway server per process

`get_server()` with no data
directory returns the *same* server on every call in a process, so two
libraries that each embed PostgreSQL do not start two postmasters.
`get_server(isolated=True)` gives a call a private throwaway cluster.

### Handles are counted across processes

Each data directory has a file lock
and a `.handle_pids.json` list of the processes holding it. A second process
calling `get_server(same_path)` attaches to the running server instead of
starting another. The server stops (or is deleted) only when the last live
holder closes; holders that died without closing are pruned by PID check, so a
killed process does not pin the server forever.

### `cleanup_mode` decides what happens at the end

| mode | effect when the last handle closes |
|---|---|
| `'auto'` (default) | `'delete'` for a throwaway server, `'stop'` when you named a directory |
| `'stop'` | server stopped, data kept |
| `'delete'` | server stopped, directory removed |
| `None` | server left running |

### The data directory is checked before it is touched

It is created if
missing and set to `0700` on POSIX. A non-empty directory that is not a
PostgreSQL data directory, or one created by a different PostgreSQL major,
raises (`UpgradeRequiredError` for the latter) instead of being initialised
over.

### Transport

On Linux and macOS the server listens on a Unix socket only, no
TCP port, so nothing appears on the network and ports never collide. The socket
goes in the data directory, or in the per-user runtime directory when that path
would exceed the Unix socket length limit (about 104 bytes). On Windows it
listens on `127.0.0.1` at a free port. Pass `host=` to add TCP (see
[Server settings](#server-settings)).

### Running as root

PostgreSQL refuses to run as root. When the Python process
is root (common in CI containers), the package creates a system user
`postgres_embedded` and runs every server binary as that user, handing it the
data directory, the base-backup copies `restore_to_point` makes and the WAL
archive directory.

### Settings are fixed per open server

Asking `get_server()` for different
`config=` on a server that is already open raises, rather than silently
returning a server with the old settings. Close every handle first, or use
`pg.reconfigure()`.

### Throwaway clusters start fast

A throwaway cluster (`get_server()` with no data directory) is copied from a
cached, freshly initialised cluster instead of running `initdb` each time. The
copy uses `cp -c` (an APFS clone) on macOS, `cp --reflink=auto` on Linux and
`shutil.copytree` elsewhere. A warm start took 0.73 s against 1.28 s cold on
macOS arm64.

The cache lives in the user cache directory (`~/Library/Caches/postgres-embedded`
on macOS, `~/.cache/postgres-embedded` on Linux), mode `0700`. Set
`POSTGRES_EMBEDDED_CACHE_DIR` to move it. It keeps one entry of about 38 MB per
configuration, keyed by the binaries and the initdb arguments; entries from other
package versions are deleted when a new one is built. The cache is not used when
a password is given, when running as root, or with
`POSTGRES_EMBEDDED_INITDB_CACHE=0`. `postgres_embedded.clear_initdb_cache()`
empties it. Copies share a system identifier, which matters only for physical
backups that mix throwaway clusters.

For a test suite, `profile="test"` also turns off durability:

```python
with postgres_embedded.get_server(profile="test") as pg:    # throwaway test cluster
    ...
```

It sets `fsync`, `full_page_writes` and `synchronous_commit` off and runs
`initdb --no-sync`. A crash leaves the cluster unusable, which is acceptable for
a cluster that is deleted at exit. Use `"durable"` for a cluster you keep
and `"test"` for a throwaway one.

## Running SQL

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

### Migrations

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

### Branching a database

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

### Loading and exporting data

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

### Restore options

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

## Framework recipes

Recipes for SQLAlchemy, Alembic, Django and FastAPI are in
[`examples/recipes`](https://github.com/nyimbi/postgres-embedded/tree/main/examples/recipes).
Each runs against a real server started by `get_server()`, and
`tests/test_recipes.py` covers each one. SQLAlchemy takes its URL from the server:

```python
engine = sqlalchemy.create_engine(pg.get_uri(driver="psycopg2"))
```

Django builds `DATABASES` from `pg.env()`:

```python
env = pg.env()
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env["PGDATABASE"],
        "USER": env["PGUSER"],
        "PASSWORD": env.get("PGPASSWORD", ""),    # PGPASSWORD may be absent
        "HOST": env["PGHOST"],
        "PORT": env["PGPORT"],
    }
}
```

The Alembic environment reads its URL from the Alembic config, and the FastAPI
app starts `get_server()` in its lifespan. Run the recipe tests with
`uv run --extra test pytest tests/test_recipes.py -k sqlalchemy` (or `alembic`,
`django`, `fastapi`).


### Extension recipes

Each of the 58 bundled extensions has its own short recipe, a real task with
assertions on the result: fuzzy search with `pg_trgm`, no-overlap bookings with
`btree_gist`, nearest-neighbour search with `vector`, routing with `pgrouting`,
scheduled jobs with `pg_cron`, and so on. They live in
[`examples/recipes/extensions`](https://github.com/nyimbi/postgres-embedded/tree/main/examples/recipes/extensions),
one file per extension, and `tests/test_extension_recipes.py` runs every one and
fails if a bundled extension has none. The Read the Docs site lists them all
under "Extension recipes".

## pytest fixtures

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

## Command line

```console
$ python -m postgres_embedded --print-uri          # start a throwaway server, print, exit
postgresql://postgres:@/postgres?host=/var/folders/...

$ python -m postgres_embedded ./pgdata --database app --json
{"uri": "...", "pgdata": "...", "pid": 12345, "database": "app", "version": "19.0"}

$ eval "$(python -m postgres_embedded --env)"      # export PGHOST, PGPORT, ...
$ psql -c 'select 1'

$ python -m postgres_embedded --shell              # throwaway cluster with psql on the terminal
$ python -m postgres_embedded --doctor             # environment checks; exit 1 on any failure
```

Without `--print-uri` the command stays in the foreground until `SIGINT` or
`SIGTERM`, then shuts the server down: a database service step for CI, or a
local database with no Docker.

| flag | meaning |
|---|---|
| `pgdata` (positional) | data directory; omitted means a throwaway cluster |
| `--config KEY=VALUE` | a server setting; repeatable |
| `--extension NAME` | enable at start, preloading if needed; repeatable |
| `--database NAME` | create it if missing and point the URI at it |
| `--port`, `--host` | as in `get_server()` |
| `--cleanup-mode MODE` | as in `get_server()` |
| `--ready-file PATH` | write the URI to PATH once the server is up |
| `--check` | exit with `pg_isready`'s status |
| `--follow-log` | stream the server log to stderr |
| `--json`, `--env`, `--print-uri` | output formats |
| `--shell` | run the bundled `psql` on the terminal against the cluster; exits with psql's status, then stops or deletes the cluster per `--cleanup-mode` |
| `--doctor` | print the [environment checks](#housekeeping-and-troubleshooting) (`--json` for JSON); exits 1 if any check fails |

## Server settings

Any `postgresql.conf` setting can be applied at start, which is what extensions
with a background worker or a preload requirement need:

```python
with postgres_embedded.get_server(
    preload=["pg_cron", "pg_stat_kcache"],        # merged into shared_preload_libraries
    config={"max_connections": "200", "work_mem": "64MB"},
) as pg:
    pg.create_extension("pg_cron")
```

`preload=` accepts project names as well as library names. Change settings
later with `pg.reload()` (no restart needed), `pg.restart()`, or
`pg.reconfigure(max_connections=200)` to change and restart in one call.

### TCP

```python
with postgres_embedded.get_server(host="127.0.0.1", port=5433) as pg:
    pg.get_uri()     # postgresql://postgres:@127.0.0.1:5433/postgres
```

A taken port raises `PortInUseError` before anything starts. `socket_dir=`
places the Unix socket explicitly.

### Cluster creation options

Applied by `initdb` when this call creates the cluster; ignored for an
existing one:

```python
with postgres_embedded.get_server(
    locale=None,         # the default: builtin C.UTF-8, see below
    encoding="utf8",     # the default
    checksums=True,      # True / False / None (None = PostgreSQL 18's default: on)
    auth="trust",        # the default; see the next section
) as pg:
    ...
```

**The default locale is PostgreSQL's builtin `C.UTF-8`** (from 18.6.5). Text
sorts by Unicode code point, which no OS or glibc upgrade can change, so text
indexes stay valid across system upgrades and a laptop and a CI runner sort
identically. Case mapping and regex character classes (`upper()`, `ILIKE`,
`[[:alpha:]]`) are Unicode-aware and follow PostgreSQL's own tables, which
change only with a PostgreSQL major; `pg_upgrade` lists anything affected.
Messages, number and date formats still follow the environment.

| `locale=` | result |
|---|---|
| `None` (default) | builtin `C.UTF-8`; libc `C` if `encoding` is not UTF-8 |
| `"C.UTF-8"`, `"PG_UNICODE_FAST"` | that builtin locale (UTF-8 only) |
| `"inherit"` | the environment's `LANG`, as releases up to 18.6.4 did |
| any other name, e.g. `"C"`, `"de_DE.UTF-8"` | that libc locale |

Code-point order is not dictionary order: `'B' < 'a'`, and `'é'` sorts after
`'z'`. For human-facing ordering, sort with an explicit libc collation, for
example `ORDER BY name COLLATE "de_DE"` where the OS provides that locale
(`select collname from pg_collation` lists them), or create the cluster with a libc
locale and accept that an OS upgrade may require `REINDEX`. Existing clusters
keep the locale they were created with.

## Authentication and network exposure

The default is `trust`: anyone who can open the socket is superuser. That suits
a laptop or a test suite, and nothing shared. Password authentication needs
the superuser password at `initdb` time:

```python
import os

with postgres_embedded.get_server(
    "/srv/app/pgdata",
    auth="scram-sha-256",
    password=os.environ["PG_SUPERUSER_PASSWORD"],
) as pg:
    pg.create_user("app", password=os.environ["PG_APP_PASSWORD"], createdb=True)
    pg.add_hba_entry(address="127.0.0.1/32", method="scram-sha-256")
    pg.hba_lines()[-1]     # 'host all all 127.0.0.1/32 scram-sha-256'
    pg.set_password("app", "rotated")
```

`get_uri()`, `get_dsn()` and `env()` include the password, so tools and drivers
work unchanged. Passwords reach `initdb` through a temporary `0600` file and
`ALTER ROLE` as a psql variable, never on a command line or interpolated into
SQL.

This build is compiled without OpenSSL, so every TCP connection is plaintext.
Binding `host=` to anything beyond loopback while `auth` is `trust` logs a
warning, because anything that can reach the port is then superuser over an
unencrypted connection. Keep the server on the socket or on loopback; if other
hosts must reach it, put a TLS-terminating proxy or an SSH tunnel in front.

## Extensions

58 extensions ship in every wheel built for PostgreSQL 19 (57 on the armv7l wheel, which stays on 18.6):

| group | extensions |
|---|---|
| Geospatial | `postgis` 3.6.4 (vector core), `pgrouting` 3.8.0, `h3` 4.5.0, `earthdistance`, `cube` |
| Vectors and search | `vector` (pgvector) 0.8.6, `rum` 1.3, `pg_trgm`, `fuzzystrmatch`, `unaccent`, `dict_int`, `dict_xsyn`, `bloom` |
| Graph | `age` (Apache AGE, openCypher) 1.8.0 |
| Scheduling and partitioning | `pg_cron` 1.6, `pg_partman` 5.5.1 |
| Observability and tuning | `pg_stat_statements`, `pg_stash_advice` (PG19: stashed planner advice), `pg_stat_kcache` 2.3.2, `pg_qualstats` 2.1.4, `hypopg` 1.4.6, `pg_buffercache`, `pg_prewarm`, `pgstattuple`, `pgrowlocks`, `pg_visibility`, `pg_freespacemap`, `pageinspect`, `pg_walinspect`, `pg_logicalinspect`, `amcheck`, `pg_surgery` |
| Types | `citext`, `hstore`, `ltree`, `isn`, `seg`, `ip4r` 2.0, `semver` 0.43.0, `pg_uuidv7` 1.8, `intarray`, `btree_gin`, `btree_gist`, `lo` |
| Data access | `postgres_fdw`, `file_fdw`, `dblink`, `tablefunc`, `intagg`, `tsm_system_rows`, `tsm_system_time` |
| Triggers | `autoinc`, `insert_username`, `moddatetime`, `refint`, `tcn` |
| Testing | `pgtap` 1.3.4 |
| Languages | `plpgsql` |

Unversioned entries are PostgreSQL 19.0 contrib (Age comes from its PG19 branch; rum from a pinned master commit). Not included: PL/Python,
PL/Perl, PL/Tcl, TimescaleDB, Citus, and the PostGIS raster, topology, SFCGAL,
address standardizer and tiger geocoder components.

The inventory is a property of the wheel, readable without a server:

```python
postgres_embedded.list_extensions()                        # {'age': '1.8.0', 'postgis': '3.6.4', ...}
postgres_embedded.has_extension("pgvector")                # True
postgres_embedded.get_extension_create_name("pgvector")    # 'vector'
postgres_embedded.capabilities()                           # flags, incl. 'preload_required'
```

### Enabling them

`CREATE EXTENSION` wants the control-file name, which is not always the
project's name (pgvector installs `vector`, h3-pg installs `h3`).
`create_extension` accepts either, in any case, and is idempotent:

```python
pg.create_extension("pgvector")              # CREATE EXTENSION IF NOT EXISTS vector
pg.create_extension("postgis", schema="gis", database="app")
pg.create_extensions(["h3-pg", "pg_trgm"])   # {'h3': '4.5.0', 'pg_trgm': '1.6'}
pg.installed_extensions()
```

An unknown name raises `ExtensionNotBundledError`. Four extensions need
`shared_preload_libraries`: `pg_cron`, `pg_stat_statements`, `pg_stat_kcache`
and `pg_qualstats`. Asking for one on a server started without it raises a
`ValueError` naming the exact `preload=` to pass, rather than relaying psql's
`unrecognized configuration parameter`.

PROJ's `proj.db` ships, so `ST_Transform` works for every analytically defined
coordinate system. PROJ's grid files (about 775 MB) do not; grid-shift
transformations fall back to the plain ellipsoid.

### pg_cron

pg_cron's scheduler is one background worker bound to one database (`postgres`
by default), and the extension can only be created there. Jobs for other
databases go through `cron.schedule_in_database`, which `pg.schedule` uses for
you:

```python
with postgres_embedded.get_server(preload=["pg_cron"]) as pg:
    pg.create_extension("pg_cron")
    pg.schedule("nightly", "0 3 * * *", "vacuum analyze", database="app")
    pg.scheduled_jobs(database="app")     # [{'jobid': '1', 'name': 'nightly', ...}]
    pg.unschedule("nightly")
```

### Building your own extension against the wheel

The install tree is relocatable and carries `pg_config`, `pgxs.mk`, the server
headers and libpq's pkg-config file, so a PGXS extension compiles against the
wheel with no system PostgreSQL:

```python
import subprocess, postgres_embedded

env = postgres_embedded.pgxs_env()     # PG_CONFIG and PATH point at the bundled tree
subprocess.run(["make", "USE_PGXS=1"], cwd="my_extension", env=env, check=True)
subprocess.run(["make", "install", "USE_PGXS=1"], cwd="my_extension", env=env, check=True)
postgres_embedded.pg_config("pkglibdir")
```

Use `pgxs_env()`: without it `pgxs.mk` takes the first `pg_config` on `PATH`,
which is the system PostgreSQL's if one is installed. The extension lands in
the installed package's directory, so reinstalling the wheel removes it.

## Vector search, documents and graphs

The server side of a store, chunk, embed, search pipeline is built in. The
embedding model runs in your application; `bge-small-en-v1.5` (384 dimensions)
is a sound default.

```python
import postgres_embedded as ep

with ep.get_server("/srv/rag/pgdata") as pg:
    pg.create_vector_store("documents", dimensions=384)    # table, HNSW index, tsvector, GIN index
    pg.embed_and_store(embed, [{"text": t, "url": u} for t, u in pages])
    pg.semantic_search(query_vec, limit=5, where={"source": "docs"})
    pg.hybrid_search("turtle migration", query_vec, limit=5)   # reciprocal rank fusion
```

`embed` is any `Callable[[list[str]], list[list[float]]]`; its output is
checked against the table's dimension before anything is written. Also
available: `store_document`, `store_documents`, `seen_urls` (skip what is
already stored), `vector_store_info`, `reindex_vector`, `vacuum_vector` and
`schedule_maintenance` (pg_cron).

Two pgvector facts the helpers account for: HNSW indexes on `vector(n)` stop at
2000 dimensions (use `halfvec` or Matryoshka truncation beyond), and on 0.8 a
filtered HNSW query silently returns fewer rows than match unless
`hnsw.iterative_scan` is enabled, which `semantic_search(where=...)` does.
Model shortlist, schema, index tuning and binary-quantisation prefiltering:
[docs/vector-search.md](docs/vector-search.md).

Fetching and chunking are standard-library helpers that need no server:

```python
from postgres_embedded import fetch_page, fetch_sitemap, html_to_text, chunk_text

page = fetch_page(url, etag=previous_etag)        # conditional GET; page.not_modified on 304
urls = fetch_sitemap("https://example.com/sitemap.xml")
chunks = chunk_text(page.text, size=1200, overlap=200)
```

Apache AGE stores a property graph next to the vectors:

```python
pg.create_graph("social")
pg.cypher("social", "CREATE (:Person {name: 'ada'})-[:KNOWS]->(:Person {name: 'alan'})")
pg.cypher("social", "MATCH (p:Person) RETURN p.name", columns="(name agtype)")
pg.graph_labels("social")                          # {'Person': 2, 'KNOWS': 1, ...}
```

`cypher()` issues the `LOAD 'age'` and `search_path` that every new session
needs; raw SQL through `psql()` must do that itself.

## Running for a long time

A process that starts this once and runs for months needs things a test does
not. `profile="durable"` turns them on:

```python
with postgres_embedded.get_server("/srv/app/pgdata", profile="durable") as pg:
    ...
```

It sets log rotation (daily or 100 MB, into `pgdata/pg_log`; an unrotated log
is the ordinary way a long-lived server fills its disk), explicit `fsync`,
`full_page_writes` and `synchronous_commit`, `restart_after_crash`, data
checksums. Explicit arguments and `config=` still win. The default locale is
already deterministic, so the profile no longer changes it.

### Health and disk

```python
pg.health()
# {'running': True, 'ready': True, 'pid': 123, 'port': 5432, 'version': '19.0',
#  'uptime_seconds': 86400, 'connections': 4, 'disk_free_mb': 51234,
#  'disk_used_percent': 61.2, 'log_size_mb': 3.4}
pg.check_disk(threshold=90)    # {'path': ..., 'free_mb': ..., 'used_percent': ..., 'ok': True}
```

Cheap enough to poll. A full disk becomes a `PANIC`, and recovery needs exactly
the space that is missing, so alert on `disk_used_percent` early.

### Supervision

`restart_after_crash` recovers from a crashed backend, not from a postmaster
that was `SIGKILL`ed or OOM-killed. `supervise()` watches and restarts it:

```python
import threading
shutdown = threading.Event()
pg.supervise(interval=2.0, max_restarts=5, stop_event=shutdown,
             disk_threshold=90, on_event=print)    # emits 'restart' and 'disk_low' events
```

It is a loop inside your process, not a process supervisor: if your process
dies, nothing restarts either. Run the process under systemd, launchd or a
container restart policy for that.

### Backups that prove they restore

```python
backup = pg.backup("/srv/backups", retention=7)   # one dump per database, plus roles
pg.verify_backup(backup)                          # restores into a throwaway cluster
# {'app': 42, 'postgres': 12}                     # tables that came back, per database
pg.amcheck()                                      # pg_amcheck over tables and indexes; slow
```

Run `verify_backup` on every backup you intend to rely on: until a backup has
been restored, nobody knows whether it works.

### Point-in-time recovery

A logical backup loses everything since the last dump. Archived WAL does not:

```python
archive = pg.archive_to("/srv/wal")        # archive_mode=on via ALTER SYSTEM; restarts
base = pg.basebackup("/srv/base")          # physical base backup
# ... time passes, then a bad migration at 12:00 ...
restored = pg.restore_to_point(base, "2026-12-17 11:59:00+00",
                               pgdata="/srv/restored", archive_dir=archive)
```

`restore_to_point` copies the base backup, replays archived WAL up to the
timestamp, promotes, and returns the running restored server. Tested on Linux
and macOS; the Windows `archive_command` is written but untested.

### Incremental backups

A full base backup copies the whole cluster. An incremental one holds only
the blocks changed since an earlier backup, so frequent physical backups stay
small:

```python
full = pg.basebackup("/srv/base/mon")                        # full
tue = pg.basebackup("/srv/base/tue", incremental=full)       # changes since Monday
wed = pg.basebackup("/srv/base/wed", incremental=tue)        # changes since Tuesday

postgres_embedded.verify_basebackup(wed)     # pg_verifybackup; raises BackupVerificationError
restored = postgres_embedded.combine_backups([full, tue, wed], "/srv/restore/wed")
with postgres_embedded.get_server(restored) as pg2:    # or restore_to_point(restored, ...)
    ...
```

Incremental backups need WAL summaries reaching back to the parent backup.
`basebackup()` turns on `summarize_wal` (a reload, not a restart) before the
first backup it takes, so every full backup can start a chain; pass
`wal_summaries=False` to leave the setting alone. PostgreSQL keeps summaries
for `wal_summary_keep_time`, 10 days by default: an incremental whose parent
is older fails, and the fix is a new full backup.

`combine_backups` accepts the chain in any order (it sorts by WAL position),
needs exactly one full backup, copies rather than links so the inputs stay
usable, and needs no running server. `restore_to_point` refuses an
incremental backup and points you here. Take a new full backup after
`enable_checksums()`: `pg_combinebackup` does not recompute page checksums
across a change of checksum state.

### Data checksums

PostgreSQL 18 creates clusters with checksums on. A cluster made with
`checksums=False`, or by an older build, can gain them while stopped:

```python
postgres_embedded.checksums_enabled("/srv/app/pgdata")   # False
postgres_embedded.enable_checksums("/srv/app/pgdata")
```

### Moving to a new PostgreSQL major

The package version follows the PostgreSQL major, so when a `19.x` wheel
appears, existing data needs `pg_upgrade`, which drives both the old and the
new binaries. Keep the old wheel installed somewhere (a separate venv works):

```python
postgres_embedded.upgrade_check("/srv/app/pgdata",
                                old_bindir="/opt/pg18-venv/.../pginstall/bin")   # dry run
new_pgdata = postgres_embedded.upgrade("/srv/app/pgdata",
                                       old_bindir="/opt/pg18-venv/.../pginstall/bin")
```

It refuses a running server, a missing `old_bindir`, and a same-major
"upgrade". It copies rather than links, so the old cluster stays usable if you
abandon the attempt, matches the new cluster's checksum setting to the old one
(`pg_upgrade` requires that), and uses a short socket directory so a deep data
path cannot overflow the socket length limit. CI runs a real 17.9 to 19.0
upgrade on every push.

Upgrading the *wheel* within a major (18.6.3 to 18.6.4, say) needs no data
migration, but stop the server first: replacing binaries a running server has
mapped is undefined. The package stamps its version into
`pgdata/.postgres-embedded-version` and logs a warning when a cluster is
opened by a different one. `ALTER EXTENSION ... UPDATE` across wheel versions
is not yet tested.

## Housekeeping and troubleshooting

**Moving a data directory.** A stopped cluster can move with one call:

```python
postgres_embedded.move_pgdata("/srv/app/pgdata", "/mnt/bigdisk/pgdata")
```

On one filesystem it is a rename. Across filesystems it copies (keeping
symlinks, modes and, as root, owners), fsyncs, compares file lists and sizes,
checks every page checksum with `pg_checksums` when the cluster has them
(`verify=False` skips that read), and only then deletes the source; a failed
copy leaves the source untouched and no partial destination. It refuses a
running or open cluster, a non-empty destination, a destination inside the
source or under the throwaway root (where `reap()` would delete it), and a
tablespace stored inside the cluster. If `postgresql.auto.conf` mentions the
old path, for example an archive directory inside it, it logs a warning so you
can update that setting.

**Environment checks.** `doctor()` runs the checks that explain most setup
failures and returns one dict per check, with keys `check`, `status` (`ok`,
`warn` or `fail`), `detail` and `hint`:

```python
for item in postgres_embedded.doctor(start=True):    # start=False skips the throwaway server
    print(item["status"], item["check"], item["detail"])
```

The checks cover: the bundled binaries running and agreeing on a version;
timezone data; socket path length; System V shared-memory segments against the
limit (32 on macOS); stale throwaway servers; free space in the temp directory;
privileges (root, or Administrator on Windows); psql line editing; and the initdb
cache. With `start=True` it also starts a throwaway server and creates the
`vector` and `postgis` extensions. From the shell, `python -m postgres_embedded
--doctor` prints a table, and `--json` prints JSON:

```
OK    binaries           PostgreSQL 19.0 at ...
WARN  stale servers      4 throwaway server(s) outlived their process
      hint: postgres_embedded.reap() stops and deletes them
```

**Leftover throwaway servers.** A process killed with `SIGKILL` cannot clean
up, and its server keeps running. List and remove them:

```python
postgres_embedded.stale_servers()      # [{'pgdata': ..., 'pid': ..., 'running': True, 'size_mb': ...}]
postgres_embedded.reap(dry_run=True)   # what reap() would stop and delete
postgres_embedded.reap()
```

Only clusters under the package's temp root whose every holder is dead count
as stale; named data directories are never touched.

**Shared memory exhaustion on macOS.** macOS allows 32 System V shared memory
segments for the whole machine, and each postmaster uses one. Killed servers
leak theirs, and new servers then fail with `could not create shared memory
segment: No space left on device`. `postgres_embedded.reap_shared_memory()`
marks segments with no attached process for removal; this repository's test
suite calls it at session start and end, and yours can too. `ipcs -m` shows the current count.

**`NotBuiltError`.** The package was installed from source without building
the binaries. Use a release wheel, or run `make` first.

**Unix socket path too long.** A deep data directory can exceed the socket
length limit. The package falls back to the per-user runtime directory
automatically; pass `socket_dir=` to choose the location yourself.

**Windows, running as Administrator.** PostgreSQL's tools re-launch themselves
with a restricted token in which the Administrators group is deny-only. Since
CPython 3.12.4, `tempfile.mkdtemp()` on Windows creates directories reachable
only through owner, SYSTEM and Administrators, so under an Administrator
account the binaries cannot see them:

```
initdb: error: program "postgres" is needed by initdb but was not found in the same directory as "initdb"
```

Keep the package and data out of `mkdtemp()` trees, or grant your user an
explicit entry: `icacls <dir> /grant "%USERNAME%:(OI)(CI)F" /T`. Regular
accounts are unaffected, and an ephemeral `get_server()` creates its directory
with `mkdir` to avoid this.

**Errors.** Everything the package raises on its own account derives from
`postgres_embedded.EmbeddedPostgresError`:

| exception | raised when |
|---|---|
| `NotBuiltError` | the binaries are missing from the installed package |
| `UpgradeRequiredError` | the data directory belongs to a different PostgreSQL major |
| `ExtensionNotBundledError` | `create_extension` names something the wheel does not carry |
| `PortInUseError` | the requested TCP port is taken |
| `BackupVerificationError` | `verify_basebackup` found a damaged or incomplete base backup |
| `PsqlError` | a `psql()` statement fails (also a `subprocess.CalledProcessError`) |
| `MigrationError` | an applied migration file has changed since it ran |

Invalid arguments raise `ValueError`; a failed server binary raises
`subprocess.CalledProcessError` with its output. For a bug report, include
`postgres_embedded.build_info()` and `pg.log_tail(100)`.

## When a start fails

A failed start says where it failed, what class of cause it was, and what to do:

```text
ServerStartError: could not start the server: phase start, cause permissions.
Next: check that pgdata and the binaries are readable and writable by this user
(chmod 700 pgdata); doctor() reports the privilege state
FATAL:  could not create lock file "postmaster.pid": Permission denied
```

`blockers()` answers "what is in my way?" before starting, without changing anything:

```python
postgres_embedded.blockers(pgdata="/srv/app/pgdata", port=5432)
# [{'resource': 'postmaster', 'status': 'blocking',
#   'detail': 'pid 4242 is running on /srv/app/pgdata',
#   'action': 'stop it with pg.stop(), or start from another pgdata'}]
```

It reports a live postmaster, a stale `postmaster.pid`, a leftover socket lock, a
busy port, or (with no arguments) orphaned throwaway clusters. `python -m
postgres_embedded --doctor` runs the same check among its machine checks.

## Limitations

| limitation | why | workaround |
|---|---|---|
| No TLS | built `--without-openssl` to keep the wheel small and portable | stay on socket or loopback, or front it with a TLS proxy or SSH tunnel |
| No ICU collations | built `--without-icu` | the default builtin `C.UTF-8`, or a libc collation for dictionary order |
| No line editing in the Windows `psql` | no libedit on Windows (Linux and macOS have it) | use `--shell` on Linux or macOS, or a system `psql` |
| No musl (Alpine) wheels | GEOS, PROJ and AGE would need a second toolchain | a glibc base image |
| Single node | no replication management | use a managed or replicated PostgreSQL |
| No PL/Python, PL/Perl, TimescaleDB, Citus | not built | |
| No async API | no user has asked; `asyncio.to_thread(pg.rows, ...)` works today | |
| Extension upgrades across wheel versions untested | | `pg_dump` and restore if `ALTER EXTENSION ... UPDATE` fails |
| PITR on Windows untested | | |

## Versioning and releases

The version mirrors the bundled PostgreSQL: `MAJOR.MINOR` are PostgreSQL's, the
third number counts this package's own releases of that PostgreSQL version.
18.6.5 is the fifth packaging of PostgreSQL 18.6. A new PostgreSQL minor
resets it; a new major means a data upgrade (see above).

Each `v*` tag builds the six wheels and attaches them to a
[GitHub release](https://github.com/nyimbi/postgres-embedded/releases). PyPI
publication waits on a trusted publisher being registered for this repository;
`pip install postgres-embedded` resolves nothing until then. The project is
alpha: the API is still being shaped by its first users.

## Building and developing

```console
git clone https://github.com/nyimbi/postgres-embedded
cd postgres-embedded
make                 # about 20 minutes: a C/C++ toolchain, bison, flex and cmake
pip install -e '.[test,connect]'
pytest tests/ -q     # about 2 minutes, around 190 tests
```

`make` downloads and builds, in order, SQLite, libxml2, json-c, GEOS, PROJ,
PostgreSQL itself, then PostGIS, pgRouting (with Boost headers), h3, pgvector,
AGE and the PGXS extensions, installing everything into
`src/postgres_embedded/pginstall/`. Build-only dependencies stay in
`pgbuild/deps/`; only the shared libraries PostGIS loads at run time (GEOS,
PROJ) and `proj.db` are copied into the shipped tree, with macOS install names
rewritten to `@rpath` so the tree stays relocatable. Binaries are stripped
(and re-signed on macOS arm64).

The last build step, `pgbuild/prune_install.py`, removes extension SQL that can
never run. `PRUNE_MODE` selects how much:

| `PRUNE_MODE` | keeps | effect |
|---|---|---|
| `upgradable` (default) | the install script and every migration that ends at the shipped version | `ALTER EXTENSION ... UPDATE` works from older versions |
| `minimal` | the install script only | saves about 8.6 MB of download; no upgrade paths |
| `full` | everything upstream installs | largest |

Extensions that install *through* a migration chain (`hstore`, `pg_trgm`,
`pg_cron` and most of contrib) keep their whole chain in every mode.

Useful variables and commands:

| | |
|---|---|
| `PG_OLD_BINDIR=/path/to/pg17/bin pytest -k upgrade` | run the real major-upgrade test |
| `python tests/smoke_no_deps.py` | the dependency-free smoke test armv7l runs |
| `make clean` | drop build trees and stale CMake caches |
| `.github/workflows/build-and-test.yml` | the six-target `cibuildwheel` matrix, release and PyPI jobs |

Wheels are not run through `auditwheel repair`, because it would rewrite the
`$ORIGIN` rpaths the relocatable tree depends on. The manylinux tag is set per
target from `PG_MANYLINUX_TAG` instead; it records the build image rather than
being proven by auditwheel.

## Provenance and licence

This is a fork of [embedded-postgres](https://github.com/kainpl/embedded-postgres)
(Apache-2.0, Valeriy V. Pushkar), itself derived from
[pgserver](https://github.com/orm011/pgserver). Upstream ships PostgreSQL,
contrib and pgvector; this fork adds the geospatial stack, AGE, the PGXS
extension tier, 32-bit ARM, a macOS 11 floor, and the durability, upgrade and
authentication APIs. The distribution was renamed `postgres-embedded` (import
`postgres_embedded`) because upstream owns the original PyPI name. See `NOTICE`
for the attribution chain.

This project's code is Apache-2.0. Bundled components keep their own licences:
PostgreSQL and pgvector under the PostgreSQL License, and **PostGIS and
pgRouting under GPL-2.0-or-later**, which matters if you redistribute the
wheel inside a proprietary product. Details are in `THIRD_PARTY_NOTICES.md`.
