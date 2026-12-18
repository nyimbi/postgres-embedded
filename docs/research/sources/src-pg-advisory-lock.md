# src-pg-advisory-lock

- title: PostgreSQL documentation: Explicit Locking
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/explicit-locking.html
- fetched: 2026-12-18
- sha256: c49b2a8269cd0b24d25145eb2d3e7fbd9aaaeb8ff381038009f870d81a5ff67f
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'advisory' selected from the stored markdown (passage 1)"

> There are two ways to acquire an advisory lock in PostgreSQL: at session level or at transaction level. Once acquired at session level, an advisory lock is held until explicitly released or the session ends. Unlike standard lock requests, session-level advisory lock requests do not honor transaction semantics: a lock acquired during a transaction that is later rolled back will still be held following the rollback, and likewise an unlock is effective even if the calling transaction fails later. A lock can be acquired multiple times by its owning process; for each completed lock request there must be a corresponding unlock request before the lock is actually released. Transaction-level lock requests, on the other hand, behave more like regular lock requests: they are automatically released at the end of the transaction, and there is no explicit unlock operation. This behavior is often more convenient than the session-level behavior for short-term usage of an advisory lock. Session-level and transaction-level lock requests for the same advisory lock identifier will block each other in the expected way. If a session already holds a given advisory lock, additional requests by it will always succeed, even if other sessions are awaiting the lock; this statement is true regardless of whether the existing lock hold and new request are at session level or transaction level.

## Passage 2
- locator: "keyword 'advisory' selected from the stored markdown (passage 2)"

> PostgreSQL provides a means for creating locks that have application-defined meanings. These are called *advisory locks*, because the system does not enforce their use — it is up to the application to use them correctly. Advisory locks can be useful for locking strategies that are an awkward fit for the MVCC model. For example, a common use of advisory locks is to emulate pessimistic locking strategies typical of so-called “flat file” data management systems. While a flag stored in a table could be used for the same purpose, advisory locks are faster, avoid table bloat, and are automatically cleaned up by the server at the end of the session.

## Claim

Advisory locks let an application take named locks with session or transaction scope.

## Stop

Nothing about distributed locking.
