# src-pg-logging
- title: PostgreSQL documentation: Logging Configuration
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/runtime-config-logging.html
- fetched: 2026-12-18
- sha256: 95e4b9b775cec8d4e2483e7d5adae94229ead36584da9d0eb20b026150e02499
- conversion: trafilatura 2.0 (markdown)
- locator: "keyword 'log_min_duration_statement' selected from the stored markdown (passage 1)"
- locator: "keyword 'log_min_duration_statement' selected from the stored markdown (passage 2)"

## Passage 1
- locator: "selected from the stored markdown"

> ) #Allows sampling the duration of completed statements that ran for at least the specified amount of time. This produces the same kind of log entries as log_min_duration_statement, but only for a subset of the executed statements, with sample rate controlled by log_statement_sample_rate. For example, if you set it to `100ms`

## Passage 2
- locator: "selected from the stored markdown"

> This setting only affects log messages printed as a result of log_statement, log_min_duration_statement, and related settings. Non-zero values of this setting add some overhead, particularly if parameters are sent in binary form, since then conversion to text is required.

## Passage 3
- locator: "method-supporting line selected from the stored markdown"

> then all SQL statements that run 100ms or longer will be considered for sampling. Enabling this parameter can be helpful when the traffic is too high to log all queries. If this value is specified without units, it is taken as milliseconds. Setting this to zero samples all statement durations. `-1`

## Passage 4
- locator: "method-supporting line selected from the stored markdown"

> then all SQL statements that run 250ms or longer will be logged. Enabling this parameter can be helpful in tracking down unoptimized queries in your applications. If this value is specified without units, it is taken as milliseconds. Setting this to zero prints all statement durations. `-1`

## Passage 5
- locator: "method-supporting line selected from the stored markdown"

> ) #Sets the fraction of transactions whose statements are all logged, in addition to statements logged for other reasons. It applies to each new transaction regardless of its statements' durations. Sampling is stochastic, for example `0.1`

## Claim

log_min_duration_statement logs statements slower than a threshold, the basis of slow-query analysis.

## Stop

Nothing about log parsing tools.
