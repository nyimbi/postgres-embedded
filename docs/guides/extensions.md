# Extensions

58 extensions ship in every wheel:

| group | extensions |
|---|---|
| Geospatial | `postgis` 3.6.4 (vector core), `pgrouting` 3.8.0, `h3` 4.5.0, `earthdistance`, `cube` |
| Vectors and search | `vector` (pgvector) 0.8.6, `rum` 1.3, `pg_trgm`, `fuzzystrmatch`, `unaccent`, `dict_int`, `dict_xsyn`, `bloom` |
| Graph | `age` (Apache AGE, openCypher) 1.8.0 |
| Scheduling and partitioning | `pg_cron` 1.6, `pg_partman` 5.5.1 |
| Observability and tuning | `pg_stat_statements`, `pg_stat_kcache` 2.3.2, `pg_qualstats` 2.1.4, `hypopg` 1.4.6, `pg_buffercache`, `pg_prewarm`, `pgstattuple`, `pgrowlocks`, `pg_visibility`, `pg_freespacemap`, `pageinspect`, `pg_walinspect`, `pg_logicalinspect`, `amcheck`, `pg_surgery` |
| Types | `citext`, `hstore`, `ltree`, `isn`, `seg`, `ip4r` 2.0, `semver` 0.43.0, `pg_uuidv7` 1.8, `intarray`, `btree_gin`, `btree_gist`, `lo` |
| Data access | `postgres_fdw`, `file_fdw`, `dblink`, `tablefunc`, `intagg`, `tsm_system_rows`, `tsm_system_time` |
| Triggers | `autoinc`, `insert_username`, `moddatetime`, `refint`, `tcn` |
| Testing | `pgtap` 1.3.4 |
| Languages | `plpgsql` |

Unversioned entries are PostgreSQL 19.0 contrib. Not included: PL/Python,
PL/Perl, PL/Tcl, TimescaleDB, Citus, and the PostGIS raster, topology, SFCGAL,
address standardizer and tiger geocoder components.

The inventory is a property of the wheel, readable without a server:

```python
postgres_embedded.list_extensions()                        # {'age': '1.8.0', 'postgis': '3.6.4', ...}
postgres_embedded.has_extension("pgvector")                # True
postgres_embedded.get_extension_create_name("pgvector")    # 'vector'
postgres_embedded.capabilities()                           # flags, incl. 'preload_required'
```

## Enabling them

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

## pg_cron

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

## Building your own extension against the wheel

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
