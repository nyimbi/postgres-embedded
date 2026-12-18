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

## Claim

initdb creates a new database cluster from scratch, which is why a cached cluster template is a speed-up.

## Stop

Nothing about caching or templates.
