# src-pg-upgrade
- title: PostgreSQL documentation: pg_upgrade
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/pgupgrade.html
- fetched: 2026-12-18
- sha256: e6a7be4cc0439d38e0f639f07248caedddbb5bc8b8d3de225d74dd69c9a2ede0
- conversion: trafilatura 2.0 (markdown)
- locator: "keyword 'old-bindir' selected from the stored markdown (passage 1)"
- locator: "keyword 'old-bindir' selected from the stored markdown (passage 2)"

## Passage 1
- locator: "selected from the stored markdown"

> pg_upgrade.exe --old-datadir "C:/Program Files/PostgreSQL/12/data" --new-datadir "C:/Program Files/PostgreSQL/19/data" --old-bindir "C:/Program Files/PostgreSQL/12/bin" --new-bindir "C:/Program Files/PostgreSQL/19/bin"

## Passage 2
- locator: "selected from the stored markdown"

> can be on different file systems.) Clone mode provides the same speed and disk space advantages but does not cause the old cluster to be unusable once the new cluster is started. Clone mode also requires that the old and new data directories be in the same file system. This mode is only available on certain operating systems and file systems. Swap mode may be the fastest if there are many relations, but you will not be able to access your old cluster once the file transfer step begins. Swap mode also requires that the old and new cluster data directories be in the same file system.

## Passage 3
- locator: "method-supporting line selected from the stored markdown"

> Always run the pg_upgrade binary of the new server, not the old one. pg_upgrade requires the specification of the old and new cluster's data and executable (`bin`

## Claim

pg_upgrade migrates a cluster to a newer major version by running the new binaries against the old data directory, with --old-bindir naming the old server.

## Stop

Nothing about the Python wrapper or wheel layout.
