# Limitations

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
