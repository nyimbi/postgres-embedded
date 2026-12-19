# src-pg-savepoint
- title: PostgreSQL documentation: SAVEPOINT
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/sql-savepoint.html
- fetched: 2026-12-18
- sha256: 414b6c0c0e8c034e636faaa33f9528d4455996c78dfe162e06023ae08fa31b36
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'BEGIN; INSERT INTO table1 VALUES (1); SA' in the stored markdown"
- locator: "passage starting 'BEGIN; INSERT INTO table1 VALUES (1); SA' in the stored markdown"

## Passage 1
- locator: "passage starting 'BEGIN; INSERT INTO table1 VALUES (1); SA' in the stored markdown"

> BEGIN; INSERT INTO table1 VALUES (1); SAVEPOINT my_savepoint; INSERT INTO table1 VALUES (2); SAVEPOINT my_savepoint; INSERT INTO table1 VALUES (3); -- rollback to the second savepoint ROLLBACK TO SAVEPOINT my_savepoint; SELECT * FROM table1; -- shows rows 1 and 2 -- release the second savepoint RELEASE SAVEPOINT my_savepoint; -- rollback to the first savepoint ROLLBACK TO SAVEPOINT my_savepoint; SELECT * FROM table1; -- shows only row 1 COMMIT;

## Passage 2
- locator: "passage starting 'SQL requires a savepoint to be destroyed' in the stored markdown"

> SQL requires a savepoint to be destroyed automatically when another savepoint with the same name is established. In PostgreSQL, the old savepoint is kept, though only the more recent one will be used when rolling back or releasing. (Releasing the newer savepoint with `RELEASE SAVEPOINT`

## Passage 3
- locator: "passage starting 'A savepoint is a special mark inside a t' in the stored markdown"

> A savepoint is a special mark inside a transaction that allows all commands that are executed after it was established to be rolled back, restoring the transaction state to what it was at the time of the savepoint.

## Passage 4
- locator: "passage starting 'BEGIN; INSERT INTO table1 VALUES (1); SA' in the stored markdown"

> BEGIN; INSERT INTO table1 VALUES (1); SAVEPOINT my_savepoint; INSERT INTO table1 VALUES (2); ROLLBACK TO SAVEPOINT my_savepoint; INSERT INTO table1 VALUES (3); COMMIT;

## Passage 5
- locator: "passage starting 'Savepoints can only be established when ' in the stored markdown"

> Savepoints can only be established when inside a transaction block. There can be multiple savepoints defined within a transaction.

## Passage 6
- locator: "passage starting 'BEGIN; INSERT INTO table1 VALUES (3); SA' in the stored markdown"

> BEGIN; INSERT INTO table1 VALUES (3); SAVEPOINT my_savepoint; INSERT INTO table1 VALUES (4); RELEASE SAVEPOINT my_savepoint; COMMIT;

## Claim

SAVEPOINT, ROLLBACK TO SAVEPOINT and RELEASE manage nested transaction state inside an open transaction.

## Stop

Nothing about test frameworks.
