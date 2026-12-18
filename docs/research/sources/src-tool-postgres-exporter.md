# src-tool-postgres-exporter

- title: postgres_exporter README
- publisher: the project's maintainers
- url: https://github.com/prometheus-community/postgres_exporter
- fetched: 2026-12-18
- sha256: e11792a293189cbb5b4023a0c45ef448efdcefb6c0cf68817bd022fb6f28de87
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: keyword 'PostgreSQL' selected from the stored markdown

> Run following SQL commands only if you use PostgreSQL versions older than 10. In PostgreSQL, views run with the permissions of the user that created them so they can act as security barriers. Functions need to be created to share this data with the non-superuser. Only creating the views will leave out the most important bits of data.

## Passage 2
- locator: keyword 'PostgreSQL' selected from the stored markdown

> The PostgreSQL server's data source name is set in one of two ways. The exporter checks them in this order and the first one that is set wins:

## Claim

postgres_exporter exposes PostgreSQL metrics for Prometheus.

## Stop

Nothing about embedded servers.
