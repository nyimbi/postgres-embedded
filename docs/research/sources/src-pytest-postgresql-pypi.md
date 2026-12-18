# src-pytest-postgresql-pypi

- title: pytest-postgresql 11.0.0 on PyPI
- publisher: dbfixtures
- url: https://pypi.org/project/pytest-postgresql/
- fetched: 2026-12-18
- sha256: f5a4358df68cc782e3dbb4b67ebee74c8188defab609ad70607b94083d363ac7
- conversion: PyPI JSON API description field

## Passage 1
- locator: "Description, compatibility note"

> Tested on PostgreSQL versions >= 14. See tests for more details.

## Passage 2
- locator: "Description, fixture types"

> * **postgresql_proc** - A session-scoped fixture that starts a PostgreSQL instance on its first use and stops it when all tests are finished.

## Passage 3
- locator: "Description, template database"

> The process fixture pre-populates the database once per session into a **template database**. The client fixture then clones this template for each test, which significantly **speeds up your tests**.

## Claim

pytest-postgresql manages a server process or attaches to one, and clones a template database per test for speed.

## Stop

It assumes PostgreSQL is installed or running; it ships no server and does not manage extensions.
