# src-pg-vacuum
- title: PostgreSQL documentation: Routine Vacuuming
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/routine-vacuuming.html
- fetched: 2026-12-18
- sha256: 0dee519cd2d509ed477a918e04d7b220c2e9f962f9c9de7555d211ab01e26a34
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'as needed. log_autovacuum_min_duration a' in the stored markdown"
- locator: "passage starting 'as needed. log_autovacuum_min_duration a' in the stored markdown"
- locator: "passage starting 'as needed. log_autovacuum_min_duration a' in the stored markdown"
- locator: "passage starting 'as needed. log_autovacuum_min_duration a' in the stored markdown"
- locator: "passage starting 'as needed. log_autovacuum_min_duration a' in the stored markdown"
- locator: "passage starting 'as needed. log_autovacuum_min_duration a' in the stored markdown"
- locator: "passage starting 'as needed. log_autovacuum_min_duration a' in the stored markdown"
- locator: "passage starting 'as needed. log_autovacuum_min_duration a' in the stored markdown"
- locator: "passage starting 'as needed. log_autovacuum_min_duration a' in the stored markdown"
- locator: "passage starting 'as needed. log_autovacuum_min_duration a' in the stored markdown"
- locator: "passage starting 'as needed. log_autovacuum_min_duration a' in the stored markdown"
- locator: "passage starting 'as needed. log_autovacuum_min_duration a' in the stored markdown"
- locator: "passage starting 'as needed. log_autovacuum_min_duration a' in the stored markdown"

## Passage 1
- locator: "passage starting 'as needed. log_autovacuum_min_duration a' in the stored markdown"

> as needed. log_autovacuum_min_duration and log_autoanalyze_min_duration can be set to monitor autovacuum workers' activity.If several large tables all become eligible for vacuuming in a short amount of time, all autovacuum workers might become occupied with vacuuming those tables for a long period. This would result in other tables and databases not being vacuumed until a worker becomes available. There is no limit on how many workers might be in a single database, but workers do try to avoid repeating work that has already been done by other workers. Note that the number of running workers does not count towards max_connections or superuser_reserved_connections limits.

## Passage 2
- locator: "passage starting 'field as compared to autovacuum_multixac' in the stored markdown"

> field as compared to autovacuum_multixact_freeze_max_age. Furthermore, this component increases greatly once the age surpasses vacuum_multixact_failsafe_age or when the number of multixact member entries created exceeds approximately 2 billion entries (see Section 24.1.5.1). The final value for this component can be adjusted via autovacuum_multixact_freeze_score_weight. Note that increasing this parameter's value also lowers the age at which this component begins scaling aggressively, i.e., the scaling age is divided by its value if greater than `1.0`

## Passage 3
- locator: "passage starting 'field in the tuple header. Like transact' in the stored markdown"

> field in the tuple header. Like transaction IDs, multixact IDs are implemented as a 32-bit counter and corresponding storage, all of which requires careful aging management, storage cleanup, and wraparound handling. There is a separate storage area which holds the list of members in each multixact, which cannot wrap around but must also be managed to keep disk usage under control. The system function `pg_get_multixact_members()`

## Passage 4
- locator: "passage starting 'Autovacuum decides what to process in tw' in the stored markdown"

> Autovacuum decides what to process in two steps: first it chooses a database, then it chooses the tables within that database. The autovacuum launcher process prioritizes databases at risk of transaction ID or multixact ID wraparound, else it chooses the database processed least recently. As an exception, it skips databases with no connections or no activity since the last statistics reset, unless at risk of wraparound.

## Passage 5
- locator: "passage starting 'operations, it may be beneficial to lowe' in the stored markdown"

> operations, it may be beneficial to lower the table's autovacuum_freeze_min_age as this may allow tuples to be frozen by earlier vacuums. The number of obsolete tuples and the number of inserted tuples are obtained from the cumulative statistics system; it is an eventually-consistent count updated by each `UPDATE`

## Passage 6
- locator: "passage starting 'Tuples changed in partitions and inherit' in the stored markdown"

> Tuples changed in partitions and inheritance children do not trigger analyze on the parent table. If the parent table is empty or rarely changed, it may never be processed by autovacuum, and the statistics for the inheritance tree as a whole won't be collected. It is necessary to run `ANALYZE`

## Passage 7
- locator: "passage starting 'commands. When enabled, autovacuum check' in the stored markdown"

> commands. When enabled, autovacuum checks for tables that have had a large number of inserted, updated or deleted tuples. These checks use the statistics collection facility; therefore, autovacuum cannot be used unless track_counts is set to `true`

## Passage 8
- locator: "passage starting "PostgreSQL's MVCC transaction semantics " in the stored markdown"

> PostgreSQL's MVCC transaction semantics depend on being able to compare transaction ID (XID) numbers: a row version with an insertion XID greater than the current transaction's XID is “in the future” and should not be visible to the current transaction. But since transaction IDs have limited size (32 bits) a cluster that runs for a long time (more than 4 billion transactions) would suffer *transaction ID wraparound*: the XID counter wraps around to zero, and all of a sudden transactions that were in the past appear to be in the future — which means their output become invisible. In short, catastrophic data loss. (Actually the data is still there, but that's cold comfort if you cannot get at it.) To avoid this, it is necessary to vacuum every table in every database at least once every two billion transactions.

## Passage 9
- locator: "passage starting '*Multixact IDs* are used to support row ' in the stored markdown"

> *Multixact IDs* are used to support row locking by multiple transactions. Since there is only limited space in a tuple header to store lock information, that information is encoded as a “multiple transaction ID”, or multixact ID for short, whenever there is more than one transaction concurrently locking a row. Information about which transaction IDs are included in any particular multixact ID is stored separately in the `pg_multixact`

## Claim

Autovacuum reclaims dead tuples and prevents transaction-ID wraparound; bloat is its visible cost.

## Stop

Nothing about bloat estimation tooling.
