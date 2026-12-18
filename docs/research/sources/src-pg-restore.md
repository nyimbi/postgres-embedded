# src-pg-restore

- title: PostgreSQL documentation: pg_restore
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/app-pgrestore.html
- fetched: 2026-12-18
- sha256: a7878d32c905520508306a0f3edf2d5ef9d0e1a41e2ec72ae9e21bb1ebbbdb25
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'pg_restore' selected from the stored markdown (passage 1)"

> This option is relevant only when restoring the contents of a table which has row security. By default, pg_restore will set row_security to off, to ensure that all data is restored in to the table. If the user does not have sufficient privileges to bypass row security, then an error is thrown. This parameter instructs pg_restore to set row_security to on instead, allowing the user to attempt to restore the contents of the table with row security enabled. This might still fail if the user does not have the right to insert the rows from the dump into the table.

## Passage 2
- locator: "keyword 'pg_restore' selected from the stored markdown (passage 2)"

> pg_restore can operate in two modes. If a database name is specified, pg_restore connects to that database and restores archive contents directly into the database. Otherwise, a script containing the SQL commands necessary to rebuild the database is created and written to a file or standard output. This script output is equivalent to the plain text output format of pg_dump. Some of the options controlling the output are therefore analogous to pg_dump options.

## Claim

pg_restore restores a custom or directory archive, with parallel jobs and selective restore via list filtering.

## Stop

Nothing about verification of the restored data.
