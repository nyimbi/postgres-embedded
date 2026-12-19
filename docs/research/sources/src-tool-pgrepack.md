# src-tool-pgrepack

- title: pg_repack README
- publisher: the project's maintainers
- url: https://github.com/reorg/pg_repack
- fetched: 2026-12-18
- sha256: fd2e6fb7640af9d8a6a738af512de31178aaa2f1da9427b18613bcde29bd2f3a
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'pg_repack is a PostgreSQL extension whic' in the stored markdown"

> pg_repack is a PostgreSQL extension which lets you remove bloat from tables and indexes, and optionally restore the physical order of clustered indexes. Unlike CLUSTER and VACUUM FULL it works online, without holding an exclusive lock on the processed tables during processing. pg_repack is efficient to boot, with performance comparable to using CLUSTER directly.

## Passage 2
- locator: "passage starting 'pg_repack 1.2 introduces further new fea' in the stored markdown"

> pg_repack 1.2 introduces further new features (parallel index builds, ability to rebuild only indexes) and bugfixes. In some cases its behaviour may be different from the 1.1.x release so it shouldn't be considered a drop-in replacement: you are advised to check the documentation before upgrading from previous versions.

## Claim

pg_repack removes table and index bloat online, without holding an exclusive lock for the duration.

## Stop

Nothing about measuring which table to repack.
