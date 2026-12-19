# src-tool-pgpartman

- title: pg_partman README
- publisher: pg_partman project
- url: https://github.com/pgpartman/pg_partman
- fetched: 2026-12-18
- sha256: edab1bf9536a182f17c6078ea1f0387f8398f72e0ffc21f63688f2e159bd9d17
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'The declarative partitioning built into ' in the stored markdown"

> The declarative partitioning built into PostgreSQL provides the commands to create a partitioned table and its children. pg_partman uses the built-in declarative features that PostgreSQL provides and builds upon those with additional features and enhancements to make managing partitions easier. One key way that pg_partman extends partitioning in Postgres is by providing a means to automate the child table maintenance over time (Ex. adding new children, dropping old ones based on a retention policy). pg_partman also has features to turn an existing table into a partitioned table or vice versa.

## Passage 2
- locator: "passage starting 'Allowing multi-tenant usage of pg_partma' in the stored markdown"

> Allowing multi-tenant usage of pg_partman within a single database by multiple roles has security implications due to all users having read/write privileges to the configuration tables and function call privielges. Some mitigations are in place within pg_partman to try and help manage multi-tenancy. But allowing any role access to the config table and/or partman functions risks them being able to inject errors during maintenance or moving child tables between partition sets at will. If multi-tenant partition maintenance is required, a Row Level Security (RLS) policy can help to mitigate this issue. If RLS cannot be used, it is recommended to split those role's partitioned tables into their own dedicated databases.

## Claim

pg_partman automates partition creation and retention for PostgreSQL tables.

## Stop

Nothing about the space actually being freed.
