# src-issues-pytest-postgresql

- title: dbfixtures/pytest-postgresql issue tracker (GitHub API)
- publisher: pytest-postgresql users and maintainers
- url: https://github.com/dbfixtures/pytest-postgresql/issues
- fetched: 2026-12-18
- sha256: 57cf59570f522db44c52be202f0b8400942baaa0a6d18dbbc4b6fa4912eb1f9e
- conversion: GitHub REST API JSON rendered to markdown

## Passage 1
- locator: "issue body, quoted verbatim from the rendered markdown"

> Windows installs can now start `postgresql_proc` without `--postgresql-exec`. The plugin used to default to a Linux `pg_ctl` path, then ask `pg_config`, which the Windows installer typically leaves off `PATH`.

## Passage 2
- locator: "issue body, quoted verbatim from the rendered markdown"

> - [x] Unit tests for Program Files (newest version first), PATH fallback, and the empty Windows default

## Claim

The pytest-postgresql tracker shows platform gaps (Windows pg_ctl discovery) and connection-parameter requests beside heavy maintenance traffic.

## Stop

Issue bodies only; comments and resolutions are not included.
