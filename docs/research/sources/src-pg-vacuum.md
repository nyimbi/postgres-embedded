# src-pg-vacuum
- title: PostgreSQL documentation: Routine Vacuuming
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/routine-vacuuming.html
- fetched: 2026-12-18
- sha256: 0dee519cd2d509ed477a918e04d7b220c2e9f962f9c9de7555d211ab01e26a34
- conversion: trafilatura 2.0 (markdown)
- locator: "keyword 'autovacuum' selected from the stored markdown (passage 1)"
- locator: "keyword 'autovacuum' selected from the stored markdown (passage 2)"

## Passage 1
- locator: "selected from the stored markdown"

> as needed. log_autovacuum_min_duration and log_autoanalyze_min_duration can be set to monitor autovacuum workers' activity.If several large tables all become eligible for vacuuming in a short amount of time, all autovacuum workers might become occupied with vacuuming those tables for a long period. This would result in other tables and databases not being vacuumed until a worker becomes available. There is no limit on how many workers might be in a single database, but workers do try to avoid repeating work that has already been done by other workers. Note that the number of running workers does not count towards max_connections or superuser_reserved_connections limits.

## Passage 2
- locator: "selected from the stored markdown"

> field as compared to autovacuum_multixact_freeze_max_age. Furthermore, this component increases greatly once the age surpasses vacuum_multixact_failsafe_age or when the number of multixact member entries created exceeds approximately 2 billion entries (see Section 24.1.5.1). The final value for this component can be adjusted via autovacuum_multixact_freeze_score_weight. Note that increasing this parameter's value also lowers the age at which this component begins scaling aggressively, i.e., the scaling age is divided by its value if greater than `1.0`

## Passage 3
- locator: "method-supporting line selected from the stored markdown"

> field in the tuple header. Like transaction IDs, multixact IDs are implemented as a 32-bit counter and corresponding storage, all of which requires careful aging management, storage cleanup, and wraparound handling. There is a separate storage area which holds the list of members in each multixact, which cannot wrap around but must also be managed to keep disk usage under control. The system function `pg_get_multixact_members()`

## Passage 4
- locator: "method-supporting line selected from the stored markdown"

> Autovacuum decides what to process in two steps: first it chooses a database, then it chooses the tables within that database. The autovacuum launcher process prioritizes databases at risk of transaction ID or multixact ID wraparound, else it chooses the database processed least recently. As an exception, it skips databases with no connections or no activity since the last statistics reset, unless at risk of wraparound.

## Claim

Autovacuum reclaims dead tuples and prevents transaction-ID wraparound; bloat is its visible cost.

## Stop

Nothing about bloat estimation tooling.
