# src-tool-postgres-exporter
- title: postgres_exporter README
- publisher: the project's maintainers
- url: https://github.com/prometheus-community/postgres_exporter
- fetched: 2026-12-18
- sha256: e11792a293189cbb5b4023a0c45ef448efdcefb6c0cf68817bd022fb6f28de87
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'Run following SQL commands only if you u' in the stored markdown"
- locator: "passage starting 'Run following SQL commands only if you u' in the stored markdown"

## Passage 1
- locator: "passage starting 'Run following SQL commands only if you u' in the stored markdown"

> Run following SQL commands only if you use PostgreSQL versions older than 10. In PostgreSQL, views run with the permissions of the user that created them so they can act as security barriers. Functions need to be created to share this data with the non-superuser. Only creating the views will leave out the most important bits of data.

## Passage 2
- locator: "passage starting "The PostgreSQL server's data source name" in the stored markdown"

> The PostgreSQL server's data source name is set in one of two ways. The exporter checks them in this order and the first one that is set wins:

## Passage 3
- locator: "passage starting 'Adjust the value of the resultant promet' in the stored markdown"

> Adjust the value of the resultant prometheus value type appropriately. This helps build rich self-documenting metrics for the exporter.

## Passage 4
- locator: "passage starting 'metrics. PostgreSQL scrape-status and co' in the stored markdown"

> metrics. PostgreSQL scrape-status and configuration-reload metrics remain available. Default is`false`

## Passage 5
- locator: "passage starting 'The exporter will attempt to dynamically' in the stored markdown"

> The exporter will attempt to dynamically export additional metrics if they are added in the future, but they will be marked as "untyped". Additional metric maps can be easily created from Postgres documentation by copying the tables and using the following Python snippet:

## Claim

postgres_exporter exposes PostgreSQL metrics for Prometheus.

## Stop

Nothing about embedded servers.
