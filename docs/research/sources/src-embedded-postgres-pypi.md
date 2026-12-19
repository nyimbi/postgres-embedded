# src-embedded-postgres-pypi
- title: embedded-postgres 18.6.3 on PyPI
- publisher: Valeriy V. Pushkar
- url: https://pypi.org/project/embedded-postgres/
- fetched: 2026-12-18
- sha256: 0c79621de0fb70a91a10f73029093a57b56b2db3bbbbee6e6852026c102a7225
- conversion: PyPI JSON API description field
- locator: "README § Status, first paragraph"
- locator: "README § Status, goals list"
- locator: "README § How it is built, last paragraph"
- locator: "passage starting 'Early. This project started on 2026-09-0' in the stored markdown"

## Passage 1
- locator: "passage starting 'Early. This project started on 2026-09-0' in the stored markdown"

> Early. This project started on 2026-09-07 as a fork of
> [pgserver](https://github.com/orm011/pgserver), which had stopped at
> PostgreSQL 16.2 in mid-2024. The goals that justify a separate project:

## Passage 2
- locator: "passage starting '- **contrib** modules such as `pg_stat_s' in the stored markdown"

> - **contrib** modules such as `pg_stat_statements` shipped alongside `pgvector`.

## Passage 3
- locator: "passage starting 'Configure flags: `--without-readline --w' in the stored markdown"

> Configure flags: `--without-readline --without-icu`. No OpenSSL — the server
> is meant to listen on localhost or a Unix socket.

## Passage 4
- locator: "passage starting "with embedded_postgres.get_server('/path" in the stored markdown"

> with embedded_postgres.get_server("/path/to/pgdata") as pg:

## Passage 5
- locator: "passage starting 'Summary: PostgreSQL server binaries as a' in the stored markdown"

> Summary: PostgreSQL server binaries as a pip-installable wheel, with a small Python layer to init, start and stop it

## Claim

embedded-postgres is an early pgserver fork aiming at current PostgreSQL with contrib modules, built without OpenSSL for localhost/socket use.

## Stop

Nothing about backup, PITR, upgrades, supervision, or the extension list beyond contrib and pgvector.
