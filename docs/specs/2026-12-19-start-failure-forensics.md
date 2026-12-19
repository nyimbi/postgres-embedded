# Spec: start-failure forensics (J-SRV-03, J-SRV-18)

Date 2026-12-19. Jobs: J-SRV-03 (improve) and J-SRV-18 (new), both in the server
domain, from `docs/pfct/target.yaml`.

## Goal

A failed start explains itself: the error names the phase that failed, the
class of cause, and the next action. A separate report names whatever resource
is blocking a start (stale pid file, live postmaster, port, socket) with the
exact safe action, without guessing.

## Measured substrate

Today, a start that cannot write to its data directory raises a bare OS error
with no phase, cause or action:

```console
$ uv run python -c "... get_server(pgdata) with pgdata chmod 500 ..."
EXCEPTION: PermissionError
MESSAGE  : [Errno 13] Permission denied
```

A busy port is better, but only because it was special-cased earlier:

```console
$ get_server(port=54339) while a socket holds 54339
PortInUseError: port 54339 is already in use on 127.0.0.1; pick another one
```

A `pg_ctl` failure (shared memory exhausted, lock file held, missing library)
raises `CalledProcessError` whose message is the full argument list, and the
server log is only written to the logger:

```console
$ get_server() when SysV segments are exhausted
CalledProcessError: Command '[.../pg_ctl', '-D', ..., '-o', ...]' returned non-zero exit status 1.
```

There is no API that answers "what is blocking me?": `doctor()` checks the
machine (binaries, timezones, socket length, shared memory, stale clusters,
disk, privileges, a start), and `stale_servers()` lists orphaned throwaway
clusters, but neither inspects a given `pgdata` or a given port.

## Behaviour

1. `_start()` and the initdb/readiness paths raise `ServerStartError` (a
   `RuntimeError` and an `EmbeddedPostgresError`) instead of the raw
   `CalledProcessError` / `PermissionError` / `TimeoutExpired`.
2. `ServerStartError` carries `phase` (`'initdb'`, `'start'`, `'readiness'`),
   `cause` (a short class, e.g. `'permissions'`, `'port in use'`,
   `'stale pid or live postmaster'`, `'shared memory exhausted'`,
   `'missing binaries'`, `'unknown'`) and `action` (the next step).
3. Its message contains the phase, the cause and the action, in that order,
   and never the postgres argument list (which can carry a password).
4. `postgres_embedded.blockers(pgdata=None, port=None)` returns a list of
   dicts `{'resource', 'status', 'detail', 'action'}`:
   - `pgdata` given: a live postmaster (`status='blocking'`), a stale
     `postmaster.pid`, or leftover socket and lock files;
   - `port` given: whether it can be bound;
   - neither: orphaned throwaway clusters from `stale_servers()`.
   It never mutates anything; `action` says what to do.
5. `doctor()` gains a `blockers` check that reports the same for the runtime
   state it can see, so `--doctor` answers the question before a start.

## Acceptance criteria (from the jobs' `done` text)

- J-SRV-03: the error names the phase (initdb, start, readiness), the cause
  class (permissions, port, stale pid, missing binaries) and the next action.
- J-SRV-18: the report names the blocking resource (stale postmaster.pid,
  live postmaster, port in use, socket in use) and the exact safe action.

## Non-goals

- No fault injection (that is J-SRV-04).
- No recovery of a half-initialised directory (J-SRV-20): this tranche names
  the state, it does not repair it.
- No redaction sweep of every log line (J-SRV-32); this spec only avoids
  adding the argument list to the new error.
- No change to `doctor()`'s existing checks.

## Review

Round 1 changes: the first draft proposed parsing only `pg_ctl` stderr. The
postmaster writes its reason to the server log, not stderr, so the
classification reads `log_text()` as well. It also had no measured example; the
permission failure above was run and quoted.

Round 2 changes: `blockers()` was originally going to take a `PostgresServer`.
That would mean starting a server to ask why a server cannot start. It takes
`pgdata` and `port` instead, so it works before any start. The doctor check was
added because J-SRV-18 asks for a report, and a function nobody calls is not
one; the acceptance criteria were then re-checked against both jobs' `done`
text word by word.
