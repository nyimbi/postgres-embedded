# src-pg-initdb

- title: PostgreSQL documentation: initdb
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/app-initdb.html
- fetched: 2026-12-18
- sha256: 9ffbe5d3e271fd87609e438208415935648f76e77b4dbbf3d7357cc3f1b6c594
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: keyword 'initdb' selected from the stored markdown

> #Safely write all database files to disk and exit. This does not perform any of the normal initdb operations. Generally, this option is useful for ensuring reliable recovery after changing fsync from `off`

## Passage 2
- locator: keyword 'initdb' selected from the stored markdown

> will write instructions for how to start the cluster at the end of its output. This option causes those instructions to be left out. This is primarily intended for use by tools that wrap `initdb`

## Passage 3
- locator: "line containing 'might not have permission' selected from the stored markdown"

> will attempt to create the specified data directory, it might not have permission if the parent directory of the desired data directory is root-owned. To initialize in such a setup, create an empty data directory as root, then use `chown`

## Passage 4
- locator: "line containing 'locale settings' selected from the stored markdown"

> runs, it will print out the locale settings it has chosen. If you have complex requirements or specified multiple options, it is advisable to check that the result matches what was intended.

## Claim

initdb creates a new database cluster from scratch, which is why a cached cluster template is a speed-up.

## Stop

Nothing about caching or templates.
