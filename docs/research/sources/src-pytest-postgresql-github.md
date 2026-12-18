# src-pytest-postgresql-github

- title: dbfixtures/pytest-postgresql README
- publisher: dbfixtures
- url: https://github.com/dbfixtures/pytest-postgresql
- fetched: 2026-12-18
- sha256: 7d80d74f3b93d2e430bf0233066e78f32bb7233a9b58cb3d190da82405a5e9b6
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "README, opening line"

> This is a pytest plugin that enables you to test code relying on a running PostgreSQL database. It provides fixtures for managing both the PostgreSQL process and the client connections.

## Passage 2
- locator: "README, fixture types"

> **postgresql_proc**- A session-scoped fixture that starts a PostgreSQL instance on its first use and stops it when all tests are finished.**postgresql_noproc**- A fixture for connecting to an already running PostgreSQL instance (e.g., in Docker or CI).

## Passage 3
- locator: "README, template database paragraph"

> The process fixture pre-populates the database once per session into a **template database**. The client fixture then clones this template for each test, which significantly **speeds up your tests**.

## Claim

pytest-postgresql provides session-scoped process fixtures (or connects to an existing server) and per-test client fixtures that clone a template database.

## Stop

Assumes PostgreSQL is installed or already running; ships no binaries and says nothing about extensions.
