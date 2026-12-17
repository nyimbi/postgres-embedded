# API reference

Generated from the docstrings in `src/postgres_embedded`. The pages come from
static analysis, so building them needs neither the installed wheel nor the
PostgreSQL binaries.

## Server

::: postgres_embedded.postgres_server.PostgresServer

::: postgres_embedded.postgres_server.get_server

## Errors

::: postgres_embedded.errors

## Cluster helpers

These operate on data directories and backups, with no server open.

::: postgres_embedded.postgres_server.combine_backups

::: postgres_embedded.postgres_server.verify_basebackup

::: postgres_embedded.postgres_server.move_pgdata

::: postgres_embedded.postgres_server.upgrade_check

::: postgres_embedded.postgres_server.upgrade

::: postgres_embedded.postgres_server.reap

::: postgres_embedded.postgres_server.stale_servers

::: postgres_embedded.postgres_server.checksums_enabled

::: postgres_embedded.postgres_server.enable_checksums

::: postgres_embedded.postgres_server.clear_initdb_cache

::: postgres_embedded.doctor.doctor
