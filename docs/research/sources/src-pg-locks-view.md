# src-pg-locks-view

- title: PostgreSQL documentation: pg_locks
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/view-pg-locks.html
- fetched: 2026-12-18
- sha256: b61e48c7877c09eb2ef846ca9f7e449df97e4c669030b33b29c1ec58b3565d5f
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: keyword 'pg_locks' selected from the stored markdown

> against itself, this is very difficult to get right in detail. Such a query would have to encode knowledge about which lock modes conflict with which others. Worse, the `pg_locks`

## Passage 2
- locator: keyword 'pg_locks' selected from the stored markdown

> ) is gathered from each backend one at a time, without freezing the state of the entire lock manager, so it is possible for locks to be taken or released while information is gathered. Note, however, that these locks are known not to conflict with any other lock currently in place. After all backends have been queried for fast-path locks, the remainder of the regular lock manager is locked as a unit, and a consistent snapshot of all remaining locks is collected as an atomic action. After unlocking the regular lock manager, the predicate lock manager is similarly locked and all predicate locks are collected as an atomic action. Thus, with the exception of fast-path locks, each lock manager will deliver a consistent set of results, but as we do not lock both lock managers simultaneously, it is possible for locks to be taken or released after we interrogate the regular lock manager and before we interrogate the predicate lock manager.

## Claim

pg_locks shows the locks held and awaited, with pid, lock mode, relation and granted state.

## Stop

Nothing about resolving the blocking chain.
