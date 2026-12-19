# src-pg-functions-datetime

- title: PostgreSQL documentation: Date/Time Functions and Operators
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/functions-datetime.html
- fetched: 2026-12-18
- sha256: d47374583ea4ae3080f841a5daaed4d0469c6aaf92f69f9a84e57d623acbf89b
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'SELECT CURRENT_TIMESTAMP; SELECT now(); ' in the stored markdown"

> SELECT CURRENT_TIMESTAMP; SELECT now(); SELECT TIMESTAMP 'now'; -- but see tip below

## Passage 2
- locator: "passage starting 'transaction_timestamp() statement_timest' in the stored markdown"

> transaction_timestamp() statement_timestamp() clock_timestamp() timeofday() now()

## Passage 3
- locator: "passage starting 'value are handled in turn. First, a nonz' in the stored markdown"

> value are handled in turn. First, a nonzero months field advances or decrements the date of the timestamp by the indicated number of months, keeping the day of month the same unless it would be past the end of the new month, in which case the last day of that month is used. (For example, March 31 plus 1 month becomes April 30, but March 31 plus 2 months becomes May 31.) Then the days field advances or decrements the date of the timestamp by the indicated number of days. In both these steps the local time of day is kept the same. Finally, if there is a nonzero microseconds field, it is added or subtracted literally. When doing arithmetic on a `timestamp with time zone`

## Claim

now() is the transaction start time and transaction_timestamp() is its explicit synonym, so a SQL session's clock is set by the transaction, not by the client.

## Stop

Nothing about test frameworks.
