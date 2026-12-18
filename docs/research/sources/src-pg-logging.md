# src-pg-logging

- title: PostgreSQL documentation: Logging Configuration
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/runtime-config-logging.html
- fetched: 2026-12-18
- sha256: 95e4b9b775cec8d4e2483e7d5adae94229ead36584da9d0eb20b026150e02499
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'log_min_duration_statement' selected from the stored markdown (passage 1)"

> ) #Allows sampling the duration of completed statements that ran for at least the specified amount of time. This produces the same kind of log entries as log_min_duration_statement, but only for a subset of the executed statements, with sample rate controlled by log_statement_sample_rate. For example, if you set it to `100ms`

## Passage 2
- locator: "keyword 'log_min_duration_statement' selected from the stored markdown (passage 2)"

> This setting only affects log messages printed as a result of log_statement, log_min_duration_statement, and related settings. Non-zero values of this setting add some overhead, particularly if parameters are sent in binary form, since then conversion to text is required.

## Claim

log_min_duration_statement logs statements slower than a threshold, the basis of slow-query analysis.

## Stop

Nothing about log parsing tools.
