# src-pytest-postgresql-pypi
- title: pytest-postgresql 11.0.0 on PyPI
- publisher: dbfixtures
- url: https://pypi.org/project/pytest-postgresql/
- fetched: 2026-12-18
- sha256: f5a4358df68cc782e3dbb4b67ebee74c8188defab609ad70607b94083d363ac7
- conversion: PyPI JSON API description field
- locator: "Description, compatibility note"
- locator: "Description, fixture types"
- locator: "Description, template database"

## Passage 1
- locator: "passage starting 'Tested on PostgreSQL versions >= 14. See' in the stored markdown"

> Tested on PostgreSQL versions >= 14. See tests for more details.

## Passage 2
- locator: "passage starting '* **postgresql_proc** - A session-scoped' in the stored markdown"

> * **postgresql_proc** - A session-scoped fixture that starts a PostgreSQL instance on its first use and stops it when all tests are finished.

## Passage 3
- locator: "passage starting 'The process fixture pre-populates the da' in the stored markdown"

> The process fixture pre-populates the database once per session into a **template database**. The client fixture then clones this template for each test, which significantly **speeds up your tests**.

## Passage 4
- locator: "passage starting 'The process fixture populates the **temp' in the stored markdown"

> The process fixture populates the **template database** once, and the client fixture clones it for every test. This is fast, clean, and ensures no dangling transactions. This approach works with both ``postgresql_proc`` and ``postgresql_noproc``.

## Passage 5
- locator: "passage starting 'You can chain multiple ``postgresql_nopr' in the stored markdown"

> You can chain multiple ``postgresql_noproc`` fixtures to layer your data pre-population. Each fixture in the chain will create its own template database based on the previous one.

## Claim

pytest-postgresql manages a server process or attaches to one, and clones a template database per test for speed.

## Stop

It assumes PostgreSQL is installed or running; it ships no server and does not manage extensions.
