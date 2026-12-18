# src-pg-transaction-iso

- title: PostgreSQL documentation: Transaction Isolation
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/transaction-iso.html
- fetched: 2026-12-18
- sha256: fd699ddaab7fcd0bb6ed1f14d0a4574813b0239362030faec2193bdd0a749a30
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'serializable' selected from the stored markdown (passage 1)"

> Consistent use of Serializable transactions can simplify development. The guarantee that any set of successfully committed concurrent Serializable transactions will have the same effect as if they were run one at a time means that if you can demonstrate that a single transaction, as written, will do the right thing when run by itself, you can have confidence that it will do the right thing in any mix of Serializable transactions, even without any information about what those other transactions might do, or it will not successfully commit. It is important that an environment which uses this technique have a generalized way of handling serialization failures (which always return with an SQLSTATE value of '40001'), because it will be very hard to predict exactly which transactions might contribute to the read/write dependencies and need to be rolled back to prevent serialization anomalies. The monitoring of read/write dependencies has a cost, as does the restart of transactions which are terminated with a serialization failure, but balanced against the cost and blocking involved in use of explicit locks and `SELECT FOR UPDATE`

## Passage 2
- locator: "keyword 'serializable' selected from the stored markdown (passage 2)"

> While PostgreSQL's Serializable transaction isolation level only allows concurrent transactions to commit if it can prove there is a serial order of execution that would produce the same effect, it doesn't always prevent errors from being raised that would not occur in true serial execution. In particular, it is possible to see unique constraint violations caused by conflicts with overlapping Serializable transactions even after explicitly checking that the key isn't present before attempting to insert it. This can be avoided by making sure that *all* Serializable transactions that insert potentially conflicting keys explicitly check if they can do so first. For example, imagine an application that asks the user for a new key and then checks that it doesn't exist already by trying to select it first, or generates a new key by selecting the maximum existing key and adding one. If some Serializable transactions insert new keys directly without following this protocol, unique constraints violations might be reported even in cases where they could not occur in a serial execution of the concurrent transactions.

## Claim

PostgreSQL implements serializable isolation via SSI, which may abort a transaction with a serialization failure that clients must retry.

## Stop

Nothing about retry helper APIs.
