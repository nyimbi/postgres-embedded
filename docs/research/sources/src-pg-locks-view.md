# src-pg-locks-view
- title: PostgreSQL documentation: pg_locks
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/view-pg-locks.html
- fetched: 2026-12-18
- sha256: b61e48c7877c09eb2ef846ca9f7e449df97e4c669030b33b29c1ec58b3565d5f
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'against itself, this is very difficult t' in the stored markdown"
- locator: "passage starting 'against itself, this is very difficult t' in the stored markdown"
- locator: "passage starting 'against itself, this is very difficult t' in the stored markdown"
- locator: "passage starting 'against itself, this is very difficult t' in the stored markdown"
- locator: "passage starting 'against itself, this is very difficult t' in the stored markdown"
- locator: "passage starting 'against itself, this is very difficult t' in the stored markdown"
- locator: "passage starting 'against itself, this is very difficult t' in the stored markdown"

## Passage 1
- locator: "passage starting 'against itself, this is very difficult t' in the stored markdown"

> against itself, this is very difficult to get right in detail. Such a query would have to encode knowledge about which lock modes conflict with which others. Worse, the `pg_locks`

## Passage 2
- locator: "passage starting ') is gathered from each backend one at a' in the stored markdown"

> ) is gathered from each backend one at a time, without freezing the state of the entire lock manager, so it is possible for locks to be taken or released while information is gathered. Note, however, that these locks are known not to conflict with any other lock currently in place. After all backends have been queried for fast-path locks, the remainder of the regular lock manager is locked as a unit, and a consistent snapshot of all remaining locks is collected as an atomic action. After unlocking the regular lock manager, the predicate lock manager is similarly locked and all predicate locks are collected as an atomic action. Thus, with the exception of fast-path locks, each lock manager will deliver a consistent set of results, but as we do not lock both lock managers simultaneously, it is possible for locks to be taken or released after we interrogate the regular lock manager and before we interrogate the predicate lock manager.

## Passage 3
- locator: "passage starting 'Although tuples are a lockable type of o' in the stored markdown"

> Although tuples are a lockable type of object, information about row-level locks is stored on disk, not in memory, and therefore row-level locks normally do not appear in this view. If a process is waiting for a row-level lock, it will usually appear in the view as waiting for the permanent transaction ID of the current holder of that row lock.

## Passage 4
- locator: "passage starting 'While it is possible to obtain informati' in the stored markdown"

> While it is possible to obtain information about which processes block which other processes by joining `pg_locks`

## Passage 5
- locator: "passage starting 'Throughout running a transaction, a serv' in the stored markdown"

> Throughout running a transaction, a server process holds an exclusive lock on the transaction's virtual transaction ID. If a permanent ID is assigned to the transaction (which normally happens only if the transaction changes the state of the database), it also holds an exclusive lock on the transaction's permanent transaction ID until it ends. When a process finds it necessary to wait specifically for another transaction to end, it does so by attempting to acquire share lock on the other transaction's ID (either virtual or permanent ID depending on the situation). That will succeed only when the other transaction terminates and releases its locks.

## Passage 6
- locator: "passage starting 'SELECT * FROM pg_locks pl LEFT JOIN pg_s' in the stored markdown"

> SELECT * FROM pg_locks pl LEFT JOIN pg_stat_activity psa ON pl.pid = psa.pid;

## Passage 7
- locator: "passage starting 'contains one row per active lockable obj' in the stored markdown"

> contains one row per active lockable object, requested lock mode, and relevant process. Thus, the same lockable object might appear many times, if multiple processes are holding or waiting for locks on it. However, an object that currently has no locks on it will not appear at all.

## Passage 8
- locator: "passage starting 'view to get more information on prepared' in the stored markdown"

> view to get more information on prepared transactions that hold locks. (A prepared transaction can never be waiting for a lock, but it continues to hold the locks it acquired while running.) For example:

## Passage 9
- locator: "passage starting 'view does not expose information about w' in the stored markdown"

> view does not expose information about which processes are ahead of which others in lock wait queues, nor information about which processes are parallel workers running on behalf of which other client sessions. It is better to use the `pg_blocking_pids()`

## Claim

pg_locks shows the locks held and awaited, with pid, lock mode, relation and granted state.

## Stop

Nothing about resolving the blocking chain.
