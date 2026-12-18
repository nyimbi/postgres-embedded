# src-testcontainers-pypi

- title: testcontainers 4.15.0 on PyPI
- publisher: Sergey Pirogov
- url: https://pypi.org/project/testcontainers/
- fetched: 2026-12-18
- sha256: 094add2a1a27096a2749f5ede2b2d67fc2f990df22768c857a2b104d5dd92915
- conversion: PyPI JSON API description field

## Passage 1
- locator: "Header, Summary"

> Summary: Python library for throwaway instances of anything that can run in a Docker container

## Passage 2
- locator: "README, opening paragraph"

> `testcontainers-python` facilitates the use of Docker containers for functional and integration testing.

## Passage 3
- locator: "README, getting started"

> The snippet above will spin up a postgres database in a container. The `get_connection_url()` convenience method returns a `sqlalchemy` compatible url we use to connect to the database and retrieve the database version.

## Claim

testcontainers-python provides throwaway Docker-backed services, including Postgres, with a SQLAlchemy-compatible connection URL.

## Stop

Nothing on non-Docker operation, extensions, or lifecycle beyond the container.
