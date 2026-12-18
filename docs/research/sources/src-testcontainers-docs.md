# src-testcontainers-docs

- title: Testcontainers PostgreSQL module
- publisher: Testcontainers / AtomicJar
- url: https://testcontainers.com/modules/postgresql/
- fetched: 2026-12-18
- sha256: e058ad9d7234c1c5ad98a8e858be60178ea4f6300b4201ab2bce1717b8c819cb
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "§ Description"

> PostgreSQL, also known as Postgres, is a free and open-source relational database management system emphasizing extensibility and SQL compliance.

## Passage 2
- locator: "§ Examples, Java usage"

> var postgres = new PostgreSQLContainer(DockerImageName.parse("postgres:16-alpine"));

## Passage 3
- locator: "§ Examples, Python dependency"

> pip install testcontainers[postgres]

## Passage 4
- locator: "§ Examples, Python usage block"

> with PostgresContainer("postgres:16") as postgres:
> engine = sqlalchemy.create_engine(postgres.get_connection_url())

## Claim

Testcontainers runs PostgreSQL in a Docker container from several languages, with a Python module exposing PostgresContainer and a connection URL.

## Stop

It says nothing about running without Docker, bundled extensions, or performance.
