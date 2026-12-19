# src-alembic
- title: Alembic tutorial
- publisher: Alembic project
- url: https://alembic.sqlalchemy.org/en/latest/tutorial.html
- fetched: 2026-12-18
- sha256: 071de575bd66dfa73dde579e21b4edbcbfb8df7e436c6c9e73bb85d810b78178
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting '- when set to ‘true’, revision files tha' in the stored markdown"
- locator: "passage starting '- when set to ‘true’, revision files tha' in the stored markdown"

## Passage 1
- locator: "passage starting '- when set to ‘true’, revision files tha' in the stored markdown"

> - when set to ‘true’, revision files that only exist as .pyc or .pyo files in the versions directory will be used as versions, allowing “sourceless” versioning folders. When left at the default of ‘false’, only .py files are consumed as version files.`version_locations`

## Passage 2
- locator: "passage starting 'Any time we need to refer to a revision ' in the stored markdown"

> Any time we need to refer to a revision number explicitly, we have the option to use a partial number. As long as this number uniquely identifies the version, it may be used in any command in any place that version numbers are accepted:

## Passage 3
- locator: "passage starting '- This directory holds the individual ve' in the stored markdown"

> - This directory holds the individual version scripts. Users of other migration tools may notice that the files here don’t use ascending integers, and instead use a partial GUID approach. In Alembic, the ordering of version scripts is relative to directives within the scripts themselves, and it is theoretically possible to “splice” version files in between others, allowing migration sequences from different branches to be merged, albeit carefully by hand.

## Passage 4
- locator: "passage starting '- This is a Python script that is run wh' in the stored markdown"

> - This is a Python script that is run whenever the alembic migration tool is invoked. At the very least, it contains instructions to configure and generate a SQLAlchemy engine, procure a connection from that engine along with a transaction, and then invoke the migration engine, using the connection as a source of database connectivity.The

## Claim

Alembic migrations are revisions applied and rolled back by upgrade/downgrade, with a revision chain.

## Stop

Nothing about test harnesses.
