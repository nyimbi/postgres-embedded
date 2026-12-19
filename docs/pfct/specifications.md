# Full capability specifications (continued)

Companion to `catalog.md`. Each specification covers one target job with: the problem and its evidence, the user and the moment, the experience step by step including edge cases and failure states, acceptance criteria, the metric and target, non-goals, the technical design, and open questions. The first four are in `catalog.md`; these follow in priority order.

---

## J-SRV-08 Know my authentication setup is unsafe before someone else connects

- **The problem, with evidence.** The server defaults to trust authentication for the local user, and listening beyond loopback with trust only logs a warning (HANDOFF tradeoff 6). The PostgreSQL docs say password-based authentication depends on how the password is stored, and SCRAM avoids a sniffable exchange; they also describe pg_hba.conf as per-connection records. A user exposing the server to a network has no way to be told.
- **The user and the moment.** A developer who sets `host="0.0.0.0"` to let a colleague connect, minutes before doing it - or an operator reviewing a service's config.
- **The experience.** `pg.auth_report()` returns findings, each with a severity, the file and line (or the listener address), and the exact fix: `trust` rule reachable from a non-loopback address; a `host` rule with `md5` where `scram-sha-256` is available; a rule with no address restriction; a password set for a role but `trust` in effect; the server listening on all interfaces. Edge cases: no pg_hba.conf (report the default), an unreadable file (report the permission, not a silent pass), a rule commented out (not a finding), IPv6 (`::1` is loopback), a `local` rule (socket only, not network-reachable). The output is ordered by severity and says "no findings" explicitly when clean.
- **Acceptance criteria.** A report names trust-auth exposure, missing password encryption and weak hba rules, with the exact lines.
- **The metric and target.** Unsafe facts reported per unsafe fixture: 100%; false positives on the shipped default config: 0.
- **Non-goals.** Does not change the configuration (J-SRV-27 does that); does not block the start; does not audit roles' privileges.
- **Technical design.** Parse pg_hba.conf into records (type, database, user, address, method), join with the listening addresses from `postmaster.pid`/settings, classify. Findings are a list of objects (`severity`, `where`, `fix`).
- **Open questions.** Should the start warn once, and the report be on request only? Is an `md5` rule a finding when `scram` is the stored method?

## J-SRV-06 Know before the disk fills whether WAL growth will exhaust it

- **The problem, with evidence.** The checkpointer bounds WAL between checkpoints by `max_wal_size` or `checkpoint_timeout`, whichever comes first (archived WAL configuration page). A long transaction or a busy load can fill a disk before anyone notices; the failure is "No space left on device", after the fact.
- **The user and the moment.** An operator before a bulk load or a long-running job, asking "will this fit?".
- **The experience.** `pg.wal_budget()` returns the configured ceiling (`max_wal_size`), the WAL generated since the last checkpoint, the observed WAL rate over the last minute (from segment sizes and timestamps), the projected time to the ceiling, the free disk, and a verdict (`ok`, `tight`, `will_exhaust` with the margin in MB and minutes). Edge cases: no WAL activity (rate 0, verdict ok), a checkpoint just happened (counter reset), the archive failing and retaining segments (reported as retained WAL beyond the ceiling, the real disk hog), a different filesystem for pg_wal (both free values shown).
- **Acceptance criteria.** An advisor reports the checkpoint-based WAL ceiling, current WAL usage, and a warning with the margin left.
- **The metric and target.** Predicted ceiling error against an actual measured peak: <= 10%; warning margin shown in MB.
- **Non-goals.** Does not tune `max_wal_size`; does not delete WAL (that would be data loss); does not replace monitoring.
- **Technical design.** `pg_ls_waldir` for segment sizes, `pg_stat_wal` for counters, `shutil.disk_usage` for the mount, `SHOW max_wal_size, checkpoint_timeout`. The rate is a short window sample kept in memory.
- **Open questions.** Should the advisor sample continuously in the background of a long server, or only on request?

## J-DAT-25 Consume database changes as a stream instead of polling

- **The problem, with evidence.** Polling a timestamp column misses deletes and races with commits; PostgreSQL's logical decoding (archived) consumes the WAL through a replication slot, and the consumer must advance the slot or WAL accumulates forever.
- **The user and the moment.** A developer whose second service (a search index, a cache, a webhook sender) must react to row changes, and an operator who will be paged when the disk fills because a consumer died.
- **The experience.** `with pg.changes("public.orders") as stream:` yields dicts `{"action": "insert|update|delete", "table": ..., "old": ..., "new": ..., "lsn": ...}`; each item is acknowledged only when the loop body returns (an exception does not acknowledge). `stream.retained_bytes` and `stream.lag_seconds` are readable inside the loop; an abandoned stream's slot is reported by `pg.changes_status()` with its owner and retained bytes, and dropped only by a confirmed call. Edge cases: a table without a primary key (update/old tuple unavailable - the message says so), a schema change while streaming (decoded with the new schema), the server restarting (the stream raises a named `StreamInterrupted` with the LSN, the slot survives), the consumer slower than the writer (lag grows, and the status says who is responsible), a slot left by a dead process (reported, never auto-dropped).
- **Acceptance criteria.** A logical slot streams inserts/updates/deletes, the consumer acknowledges them, and the slot's retained WAL stays bounded.
- **The metric and target.** Retained WAL across idle periods: no growth; changes acknowledged per commit: 100%; orphan slot auto-dropped: 0.
- **Non-goals.** Does not provide a full Debezium-style connector ecosystem, does not transform data, and does not replicate to another server (J-DAT-26 is the read-only standby).
- **Technical design.** `pg_logical_slot_get_changes` (or peek plus explicit advance) over a slot created with `pg_create_logical_replication_slot(..., 'pgoutput')` decoded by the wrapper's own decoder, or `test_decoding` if the wheel carries it; the API is a context manager with an ack per item.
- **Open questions.** Which output plugin can the wheel rely on across platforms? Should the stream expose the raw WAL message for a custom decoder?

## J-EXT-07 See an ANN index build progress and know whether it is stuck

- **The problem, with evidence.** An HNSW build on a large table takes minutes and holds resources; PostgreSQL's progress reporting (archived: pg_stat_progress_create_index) reports phase and rows done, but the user must poll it, and a build waiting on a lock looks identical to a slow one.
- **The user and the moment.** A developer who ran `CREATE INDEX ... USING hnsw` and is deciding whether to wait or cancel.
- **The experience.** `pg.index_build_status()` returns for each in-progress build: the table, index method, phase, tuples done and total, percent, elapsed, and a state of `building`, `waiting on lock` (with the holder's pid and query) or `idle`. Edge cases: no build in progress (empty list stated), several builds (one row each), a build whose backend died (absent, not stuck at 99%), a build in a different database (not visible, said).
- **Acceptance criteria.** Progress (phase, rows done) is reported, or a reason it cannot be is given.
- **The metric and target.** Stuck detection: a build waiting on a lock is classified as waiting within one poll; a false "building" verdict for a blocked build: 0.
- **Non-goals.** Does not cancel the build (J-SRV-40-style confirmation is the pattern if added); does not tune index parameters.
- **Technical design.** `pg_stat_progress_create_index` joined with `pg_locks`/`pg_stat_activity` on the build's pid; a small state machine over two samples to tell slow from stuck.
- **Open questions.** What sample interval distinguishes slow from stuck without false alarms?
