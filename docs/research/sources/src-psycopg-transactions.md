# src-psycopg-transactions

- title: psycopg 3 documentation: Transactions
- publisher: psycopg project
- url: https://www.psycopg.org/psycopg3/docs/basic/transactions.html
- fetched: 2026-12-18
- sha256: 5d3f9555f276dec1d69f72a717102f37af50614e5efcd374bdfbd183cb5fe9f6
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'Transaction blocks can also be nested (i' in the stored markdown"

> Transaction blocks can also be nested (internal transaction blocks are implemented using SAVEPOINT): an exception raised inside an inner block has a chance of being handled without completely failing outer operations. The following is an example where a series of operations interact with the database: operations are allowed to fail; at the end we also want to store the number of operations successfully processed.

## Passage 2
- locator: "passage starting 'The format in which the Xids are convert' in the stored markdown"

> The format in which the Xids are converted into strings passed to the database is the same as the one used by the PostgreSQL JDBC driver: this should allow interoperation between tools written in Python and in Java. For example a recovery tool written in Python would be able to recognize the components of transactions produced by a Java program.

## Passage 3
- locator: "passage starting 'isolation level are exposed to serializa' in the stored markdown"

> isolation level are exposed to serialization

## Claim

psycopg 3 manages transactions and supports savepoints and rollback.

## Stop

Nothing about advisory locks.
