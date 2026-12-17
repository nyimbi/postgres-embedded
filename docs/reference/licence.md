# Provenance and licence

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
