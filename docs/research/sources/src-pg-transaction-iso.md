# src-pg-transaction-iso
- title: PostgreSQL documentation: Transaction Isolation
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/transaction-iso.html
- fetched: 2026-12-18
- sha256: fd699ddaab7fcd0bb6ed1f14d0a4574813b0239362030faec2193bdd0a749a30
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'Consistent use of Serializable transacti' in the stored markdown"
- locator: "passage starting 'Consistent use of Serializable transacti' in the stored markdown"
- locator: "passage starting 'Consistent use of Serializable transacti' in the stored markdown"
- locator: "passage starting 'Consistent use of Serializable transacti' in the stored markdown"
- locator: "passage starting 'Consistent use of Serializable transacti' in the stored markdown"
- locator: "passage starting 'Consistent use of Serializable transacti' in the stored markdown"
- locator: "passage starting 'Consistent use of Serializable transacti' in the stored markdown"

## Passage 1
- locator: "passage starting 'Consistent use of Serializable transacti' in the stored markdown"

> Consistent use of Serializable transactions can simplify development. The guarantee that any set of successfully committed concurrent Serializable transactions will have the same effect as if they were run one at a time means that if you can demonstrate that a single transaction, as written, will do the right thing when run by itself, you can have confidence that it will do the right thing in any mix of Serializable transactions, even without any information about what those other transactions might do, or it will not successfully commit. It is important that an environment which uses this technique have a generalized way of handling serialization failures (which always return with an SQLSTATE value of '40001'), because it will be very hard to predict exactly which transactions might contribute to the read/write dependencies and need to be rolled back to prevent serialization anomalies. The monitoring of read/write dependencies has a cost, as does the restart of transactions which are terminated with a serialization failure, but balanced against the cost and blocking involved in use of explicit locks and `SELECT FOR UPDATE`

## Passage 2
- locator: "passage starting "While PostgreSQL's Serializable transact" in the stored markdown"

> While PostgreSQL's Serializable transaction isolation level only allows concurrent transactions to commit if it can prove there is a serial order of execution that would produce the same effect, it doesn't always prevent errors from being raised that would not occur in true serial execution. In particular, it is possible to see unique constraint violations caused by conflicts with overlapping Serializable transactions even after explicitly checking that the key isn't present before attempting to insert it. This can be avoided by making sure that *all* Serializable transactions that insert potentially conflicting keys explicitly check if they can do so first. For example, imagine an application that asks the user for a new key and then checks that it doesn't exist already by trying to select it first, or generates a new key by selecting the maximum existing key and adding one. If some Serializable transactions insert new keys directly without following this protocol, unique constraints violations might be reported even in cases where they could not occur in a serial execution of the concurrent transactions.

## Passage 3
- locator: "passage starting 'The *Serializable* isolation level provi' in the stored markdown"

> The *Serializable* isolation level provides the strictest transaction isolation. This level emulates serial transaction execution for all committed transactions; as if transactions had been executed one after another, serially, rather than concurrently. However, like the Repeatable Read level, applications using this level must be prepared to retry transactions due to serialization failures. In fact, this isolation level works exactly the same as Repeatable Read except that it also monitors for conditions which could make execution of a concurrent set of serializable transactions behave in a manner inconsistent with all possible serial (one at a time) executions of those transactions. This monitoring does not introduce any blocking beyond that present in repeatable read, but there is some overhead to the monitoring, and detection of the conditions which could cause a *serialization anomaly* will trigger a *serialization failure*.

## Passage 4
- locator: "passage starting 'A sequential scan will always necessitat' in the stored markdown"

> A sequential scan will always necessitate a relation-level predicate lock. This can result in an increased rate of serialization failures. It may be helpful to encourage the use of index scans by reducing random_page_cost and/or increasing cpu_tuple_cost. Be sure to weigh any decrease in transaction rollbacks and restarts against any overall change in query execution time.

## Passage 5
- locator: "passage starting 'To guarantee true serializability Postgr' in the stored markdown"

> To guarantee true serializability PostgreSQL uses *predicate locking*, which means that it keeps locks which allow it to determine when a write would have had an impact on the result of a previous read from a concurrent transaction, had it run first. In PostgreSQL these locks do not cause any blocking and therefore can *not* play any part in causing a deadlock. They are used to identify and flag dependencies among concurrent Serializable transactions which in certain combinations can lead to serialization anomalies. In contrast, a Read Committed or Repeatable Read transaction which wants to ensure data consistency may need to take out a lock on an entire table, which could block other users attempting to use that table, or it may use `SELECT FOR UPDATE`

## Passage 6
- locator: "passage starting 'The SQL standard defines four levels of ' in the stored markdown"

> The SQL standard defines four levels of transaction isolation. The most strict is Serializable, which is defined by the standard in a paragraph which says that any concurrent execution of a set of Serializable transactions is guaranteed to produce the same effect as running them one at a time in some order. The other three levels are defined in terms of phenomena, resulting from interaction between concurrent transactions, which must not occur at each level. The standard notes that due to the definition of Serializable, none of these phenomena are possible at that level. (This is hardly surprising -- if the effect of the transactions must be consistent with having been run one at a time, how could you see any phenomena caused by interactions?)

## Passage 7
- locator: "passage starting 'The Repeatable Read mode provides a rigo' in the stored markdown"

> The Repeatable Read mode provides a rigorous guarantee that each transaction sees a completely stable view of the database. However, this view will not necessarily always be consistent with some serial (one at a time) execution of concurrent transactions of the same level. For example, even a read-only transaction at this level may see a control record updated to show that a batch has been completed but *not* see one of the detail records which is logically part of the batch because it read an earlier revision of the control record. Attempts to enforce business rules by transactions running at this isolation level are not likely to work correctly without careful use of explicit locks to block conflicting transactions.

## Passage 8
- locator: "passage starting 'When relying on Serializable transaction' in the stored markdown"

> When relying on Serializable transactions to prevent anomalies, it is important that any data read from a permanent user table not be considered valid until the transaction which read it has successfully committed. This is true even for read-only transactions, except that data read within a *deferrable* read-only transaction is known to be valid as soon as it is read, because such a transaction waits until it can acquire a snapshot guaranteed to be free from such problems before starting to read any data. In all other cases applications must not depend on results read during a transaction that later aborted; instead, they should retry the transaction until it succeeds.

## Passage 9
- locator: "passage starting 'ERROR: could not serialize access due to' in the stored markdown"

> ERROR: could not serialize access due to read/write dependencies among transactions

## Claim

PostgreSQL implements serializable isolation via SSI, which may abort a transaction with a serialization failure that clients must retry.

## Stop

Nothing about retry helper APIs.
