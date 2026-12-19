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

---

## J-SRV-22 Cap connections with a clear error

- **The problem, with evidence.** Under a load generator or a leaked pool, PostgreSQL reaches `max_connections` and every new connection fails with a generic "too many clients", including the administrator's (archived connection-settings page: `max_connections`, `superuser_reserved_connections`, `pg_use_reserved_connections`).
- **The user and the moment.** An operator of a small single-node service who cannot even connect to diagnose when the service is saturated.
- **The experience.** `get_server(max_connections=...)` configures the server; `pg.connection_report()` shows current, reserved and configured limits with who holds connections (per role and per database). Past a cap the wrapper raises `ConnectionCapReached(current=N, cap=M, holders=...)` before opening a socket, and the admin connection path always succeeds. Edge cases: one role with `rolconnlimit` lower than the global cap (reported per role), a connection held by a dead client (idle-in-transaction listed with age), the cap reached during a test (the fixture's error names the holders).
- **Acceptance criteria.** Past a configured cap, new connections fail with a named error and the current count, while existing work continues.
- **The metric and target.** Named error with the count: 100% of refusals; admin connection succeeds at saturation: 1 of 1.
- **Non-goals.** Does not kill idle connections automatically; does not reimplement PostgreSQL's limit (it configures it and explains it).
- **Technical design.** `max_connections`, `superuser_reserved_connections`, `reserved_connections` in the config; the report from `pg_stat_activity` grouped by usename/datname; the error class in the taxonomy.
- **Open questions.** Should idle-in-transaction sessions be terminated after a timeout by default?

## J-DAT-17 Manage replication slots so WAL does not grow without bound

- **The problem, with evidence.** A logical slot retains WAL until its consumer advances; a dead consumer fills the disk (archived logical-decoding page: slots retain WAL). The slots view documents the state fields.
- **The user and the moment.** An operator with a CDC consumer or a standby slot, before the disk fills.
- **The experience.** `pg.slot_report()` lists each slot: name, type, active, owner pid, retained bytes, restart LSN, confirmed flush LSN, and a verdict (`healthy`, `idle but bounded`, `abandoned` when inactive for N days with WAL retained). `pg.drop_slot(name, confirm=True)` refuses without confirmation and refuses an active slot. Edge cases: a slot for a standby that is temporarily down (idle, not abandoned until the threshold), a slot whose consumer never acknowledges (retained grows - the report says by how much per hour), a temporary slot (not reported as abandoned).
- **Acceptance criteria.** A report lists slots with retained WAL, lag and active state, and can drop an abandoned slot after confirming it.
- **The metric and target.** Retained WAL attributed per slot: 100%; auto-dropped slots: 0.
- **Non-goals.** Does not create slots (J-DAT-25's consumer does) and never drops without confirmation.
- **Technical design.** `pg_replication_slots` plus WAL segment sizes from `pg_ls_waldir`; a threshold for "abandoned" recorded in the report.
- **Open questions.** What idle threshold is safe for a standby slot on a laptop that sleeps?

## J-TST-04 Give every xdist worker its own isolated server

- **The problem, with evidence.** Under `pytest -n`, workers share one database by default and collide (template creation, ports, sockets); pytest-xdist runs each worker as a separate process with its own id, which the documentation describes.
- **The user and the moment.** A developer adding `-n auto` to a suite that already uses the `pg` fixtures.
- **The experience.** The plugin reads `worker_id` (or `master` with `-n0`), gives each worker its own data directory, socket directory and port, and tears it down at worker exit. `--pg-shared` opts back into one server. Edge cases: `-n0` (one server, master), a worker killed mid-test (its server reaped by the next run's stale check), a template database built per worker (each worker's template is its own), a test that asserts the worker id (available as a fixture).
- **Acceptance criteria.** N workers run concurrently, each with its own data dir and sockets, and no cross-worker interference.
- **The metric and target.** Cross-worker collisions at -n 4: 0; orphan servers after the run: 0.
- **Non-goals.** Does not balance test durations (J-TST-14) and does not share fixtures across workers.
- **Technical design.** Hook `pytest_configure`/`pytest_sessionfinish`; key the server registry by worker id; the same refcount logic as the process-shared case, scoped per worker.
- **Open questions.** Should the default be isolated or shared for a single-worker run?

## J-EXT-16 See whether cron jobs ran, failed or overlapped

- **The problem, with evidence.** pg_cron stores the schedule in `cron.job` and each run in `cron.job_run_details` (archived README), but reading them requires SQL and noticing overlaps requires comparing interval columns by hand.
- **The user and the moment.** An operator whose nightly job is late or wrong, asking "did it run, fail, or run twice?".
- **The experience.** `pg.cron_report(days=7)` lists each job with its schedule, last runs (start, duration, status), failures with the error, and overlaps (two runs of the same job whose intervals intersect). `pg.cron_failing()` returns only failures. Edge cases: a job that has never run (listed as such), a run still in progress (duration unknown), a job removed from the schedule but with history (shown as orphaned history), timezone differences between job times and the report.
- **Acceptance criteria.** A report lists each job with its last runs, outcomes and duration, and flags overlaps.
- **The metric and target.** Overlapping intervals flagged: 100%; silent double-runs: 0.
- **Non-goals.** Does not schedule jobs (J-EXT-17's helper and pg_cron's own API do) and does not delete history automatically.
- **Technical design.** SQL over `cron.job` and `cron.job_run_details`, interval intersection per job name; the report as rows of dicts.
- **Open questions.** Should the report enforce a retention policy for `job_run_details`?
