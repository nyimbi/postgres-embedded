# src-alembic

- title: Alembic tutorial
- publisher: Alembic project
- url: https://alembic.sqlalchemy.org/en/latest/tutorial.html
- fetched: 2026-12-18
- sha256: 071de575bd66dfa73dde579e21b4edbcbfb8df7e436c6c9e73bb85d810b78178
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'revision' selected from the stored markdown (passage 1)"

> - when set to ‘true’, revision files that only exist as .pyc or .pyo files in the versions directory will be used as versions, allowing “sourceless” versioning folders. When left at the default of ‘false’, only .py files are consumed as version files.`version_locations`

## Passage 2
- locator: "keyword 'revision' selected from the stored markdown (passage 2)"

> Any time we need to refer to a revision number explicitly, we have the option to use a partial number. As long as this number uniquely identifies the version, it may be used in any command in any place that version numbers are accepted:

## Claim

Alembic migrations are revisions applied and rolled back by upgrade/downgrade, with a revision chain.

## Stop

Nothing about test harnesses.
