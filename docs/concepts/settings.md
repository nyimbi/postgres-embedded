# Server settings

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

## TCP

```python
with postgres_embedded.get_server(host="127.0.0.1", port=5433) as pg:
    pg.get_uri()     # postgresql://postgres:@127.0.0.1:5433/postgres
```

A taken port raises `PortInUseError` before anything starts. `socket_dir=`
places the Unix socket explicitly.

## Cluster creation options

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
