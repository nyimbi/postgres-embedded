# src-pg-controldata

- title: PostgreSQL documentation: pg_controldata
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/app-pgcontroldata.html
- fetched: 2026-12-19
- sha256: e53b7d94f01fb9540a7174dea21a854b2e6a08a1d27fc525e0415b2443b23db8
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: keyword 'identifier' or 'system' selected from the stored markdown

> This utility can only be run by the user who initialized the cluster because it requires read access to the data directory. You can specify the data directory on the command line, or use the environment variable `PGDATA`

## Passage 2
- locator: keyword 'identifier' or 'system' selected from the stored markdown

> If you see anything in the documentation that is not correct, does not match your experience with the particular feature or requires further clarification, please use this form to report a documentation issue.

## Claim

pg_controldata prints the control file's contents, including the database cluster's system identifier and state.

## Stop

Nothing about moving a cluster.
