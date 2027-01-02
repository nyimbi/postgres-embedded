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

- **The problem, with evidence.** A logical slot retains WAL until its consumer advances; a dead consumer fills the disk (archived logical-decoding page: slots retain WAL). The slots view documents state fields including `wal_status`, `safe_wal_size`, and the `max_slot_wal_keep_size` bound.
- **The user and the moment.** An operator with a CDC consumer or a standby slot, before the disk fills.
- **The experience.** `pg.slot_report()` lists each slot: name, type, active, owner pid, retained bytes, restart LSN, confirmed flush LSN, `wal_status`, `safe_wal_size`, and a verdict (`healthy`, `idle but bounded`, `abandoned` when inactive for N days with WAL retained). `pg.drop_slot(name, confirm=True)` refuses without confirmation and refuses an active slot. Edge cases: a slot for a standby that is temporarily down (idle, not abandoned until the threshold), a slot whose consumer never acknowledges (retained grows - the report says by how much per hour), a temporary slot (not reported as abandoned).
- **Acceptance criteria.** A report lists slots with retained WAL, lag and active state (including `wal_status`/`safe_wal_size`/`max_slot_wal_keep_size` context), and can drop an abandoned slot after confirming it.
- **The metric and target.** Retained WAL attributed per slot: 100%; auto-dropped slots: 0.
- **Non-goals.** Does not create slots (J-DAT-25's consumer does) and never drops without confirmation.
- **Technical design.** `pg_replication_slots` (`wal_status`, `safe_wal_size`, restart/confirmed LSNs) plus WAL segment sizes from `pg_ls_waldir`; compare against `max_slot_wal_keep_size`; a threshold for "abandoned" recorded in the report.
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

---

## J-SRV-09 Know whether a locale change will silently invalidate text indexes

- **The problem, with evidence.** A collation's sort order can change when libc or the locale provider changes; PostgreSQL's collation docs describe deterministic and nondeterministic collations and their providers, and pg_upgrade reports collation-version mismatches. A changed sort order silently corrupts text index lookups.
- **The user and the moment.** An operator about to upgrade a wheel (a new PostgreSQL minor, a new macOS/glibc) with text indexes in place.
- **The experience.** `pg.collation_audit()` reports per database: the stored provider, locale, collation and ctype versions (from `pg_database`), compared with what the current binaries and libc would produce; per index using a text type (from `pg_index`/`pg_attribute`), whether it depends on the changed collation; a verdict (`stable`, `changed`, `unknown` when versions are not recorded). `pg.reindex_affected(confirm=True)` runs `REINDEX` for the affected indexes. Edge cases: a database created without version records (reported unknown, not stable), nondeterministic collations (reported separately), ICU not built (provider reported as libc), no text indexes (explicit empty result).
- **Acceptance criteria.** A check compares the cluster's provider/locale against the current default and names affected indexes before any upgrade.
- **The metric and target.** Affected indexes named / affected indexes present: 100%.
- **Non-goals.** Does not change the database's collation; does not run the upgrade (J-DAT-30) and does not guess when versions are unrecorded.
- **Technical design.** Read `datlocprovider`, `datcollate`, `datctype`, `datcollversion` from `pg_database`; compare with `pg_collation_actual_version(oid)`; enumerate text-typed index columns via `pg_index`/`pg_opclass`.
- **Open questions.** Which libc version string is comparable across the wheel's platforms?

## J-DAT-32 Know a point-in-time restore reached exactly the target

- **The problem, with evidence.** A PITR restore stops at a recovery target, but an operator cannot tell from the exit status whether the target was reached, overshot, or fell short because a WAL segment was missing (the archived PITR page describes the target and the timeline switch).
- **The user and the moment.** Right after "I restored to 14:00" - did the bad `DROP TABLE` at 14:01 survive?
- **The experience.** `pg.restore_drill(target_time=...)` returns a verdict: `reached` (with the last commit timestamp and LSN), `stopped short` (the archive ends before the target, with the last available LSN), or `overshot` (the target is after the bad change - the caller's probe detects it). The caller supplies a probe SQL that must return a sentinel (e.g. `select to_regclass('public.orders')`); the drill runs it on the restored cluster before deleting it. Edge cases: no WAL after the base backup (stopped short), the probe raises (reported with the server's error), the target in the middle of a transaction (the restored state excludes it - explained).
- **Acceptance criteria.** The restored cluster's last commit is at or before the target and a probe shows the bad change is absent.
- **The metric and target.** Verdicts reported for every drill: 100%; silent overshoot: 0.
- **Non-goals.** Does not choose the target for the user (J-DAT-28 suggests one) and does not keep the restored cluster.
- **Technical design.** Restore in a scratch cluster with `recovery_target_time`; read `pg_last_xact_replay_timestamp()` and the timeline; run the probe; report.
- **Open questions.** Should the probe run inside a read-only transaction to be safe?

## J-EXT-24 Downgrade an extension after a bad upgrade

- **The problem, with evidence.** `ALTER EXTENSION ... UPDATE` moves along update scripts; if the new version breaks the app, the operator has no recorded previous state and often no downward script (the archived ALTER EXTENSION page documents the syntax and the update path).
- **The user and the moment.** Minutes after an upgrade that broke a query, with the database still open.
- **The experience.** Before any upgrade, `pg.upgrade_extensions(record=True)` writes each extension's version and installed objects to a manifest under the server's runtime directory. `pg.downgrade_extension(name, to=version, confirm=True)` checks the manifest, checks that a downward path exists (a `name--new--old.sql` script or a reinstall of the old version), refuses without confirmation, and reports the result. Edge cases: no manifest (refused with "no recorded previous state"), no downward script (refused, and the manifest names what the old version installed so the operator can restore from a dump), objects created since the upgrade (named, not silently dropped).
- **Acceptance criteria.** The downgrade target is named, its path exists, and the extension works again afterwards.
- **The metric and target.** Downgrades that succeed when a path exists: 100%; silent data loss: 0.
- **Non-goals.** Does not fabricate a downward script and does not restore a whole database.
- **Technical design.** The manifest is a YAML file per database; the downgrade runs `ALTER EXTENSION ... UPDATE TO` or a drop-and-recreate from the recorded objects, inside a transaction where possible.
- **Open questions.** Is drop-and-recreate ever safe for an extension with data (PostGIS geometry columns)?

## J-SRV-18 Find out which lock, pid or port is blocking a start

- **The problem, with evidence.** A failed start leaves a stale `postmaster.pid`, a live postmaster, an occupied port or a socket. pg_ctl's status reports "another server might be running" and stops there (the archived pg_ctl page documents the status mode and the pid-file contents).
- **The user and the moment.** A developer whose server will not start after a crash or a killed process.
- **The experience.** `pg.start_diagnosis()` reads the pid file, checks whether the pid is alive and whether it is a postmaster (command line), probes the port and the socket, and returns a verdict per resource: `free`, `held by <pid> <command>`, with the exact safe action (`stop the server with pg.stop()`, `remove the stale pid file`, `free the port or choose another`). `pg.start(force_clean=True)` performs the safe subset (remove a stale pid only when the process is gone) with a log line. Edge cases: a pid reused by another process (command line mismatch - reported, not killed), a port held by a different service, a socket path too long, a read-only data directory.
- **Acceptance criteria.** The report names the blocking resource and the exact safe action.
- **The metric and target.** Blocked-resource classes named correctly across four injected cases: 100%; processes killed without being the postmaster: 0.
- **Non-goals.** Does not kill an arbitrary process and does not delete a live data directory.
- **Technical design.** `postmaster.pid` (pid, data dir, port, socket dir, start time), `ps`/`psutil` for the command line, a bind probe for the port, a socket existence probe.
- **Open questions.** On Windows, what replaces the pid-file and socket probes?

---

## J-DAT-33 Know the WAL archive is continuous and readable before a restore

- **The problem, with evidence.** A restore is only as good as the WAL segments it can replay. The archived PITR page describes the sequence and timeline history files; a missing segment is discovered at restore time, when it is too late.
- **The user and the moment.** An operator after enabling archiving (or before deleting old backups), wanting to know the safety net is whole.
- **The experience.** `pg.archive_report()` walks the archive directory, parses segment names, and reports: first and last segment, gaps, unreadable or zero-length segments, timeline switches (from the history files) and the bytes per timeline. Edge cases: a compressed archive (extension recognised, naming said), a segment still being written (the last one, reported as in progress), archive_command that writes elsewhere (the configured path is what is read), an empty archive (explicit result).
- **Acceptance criteria.** A check walks the archived segments, reporting gaps, unreadable segments and timeline switches.
- **The metric and target.** Gaps reported: 100%; a restore attempted over a gap: 0.
- **Non-goals.** Does not repair the archive and does not restore (J-DAT-03/32 do).
- **Technical design.** Segment names are `TTTTTTTTXXXXXXXXYYYYYYYYZZZZZZZZ`; the expected sequence is arithmetic per timeline, with history files naming the switches.
- **Open questions.** Should it also verify each segment's checksum/size?

## J-EXT-23 Know which update paths this wheel's prune mode removed

- **The problem, with evidence.** EXTENSION update paths are the `name--old--new.sql` scripts present in the install tree; the wheel's `PRUNE_MODE` (HANDOFF tradeoff 3) keeps only scripts that land on the shipped version in `upgradable` mode. The user cannot see what was removed.
- **The user and the moment.** Before enabling an extension in an old database, or after a wheel upgrade where `ALTER EXTENSION ... UPDATE` fails with "no path".
- **The experience.** `pg.pruned_update_paths()` lists per extension: installed-capable target versions (all scripts present), the versions reachable to the current shipped version, and the versions unreachable because a script is absent. `--json` for machines. Edge cases: an extension with one version (no paths), a script present in both directions (reported), the prune mode unknown (say so, don't guess).
- **Acceptance criteria.** A report lists, per extension, the update scripts present and the target versions unreachable because of pruning.
- **The metric and target.** Unreachable targets named: 100% of those whose script is missing.
- **Non-goals.** Does not rebuild the missing scripts and does not change the wheel.
- **Technical design.** Scan `pginstall/share/extension/*--*.sql`, parse `name--old--new`, build a directed graph per extension, compare with the extension's target version.
- **Open questions.** Should the build record the prune mode in an installed metadata file so the report need not guess?

---

## J-DAT-01 Run SQL and get rows back with the right types

- **The problem, with evidence.** `rows()` goes through `json_agg`, which is great for ordinary SELECTs but fails for column types without a JSON cast (HANDOFF tradeoff 10 names AGE's `agtype`). A traceback is the worst possible answer for a developer who just wants their rows.
- **The user and the moment.** A developer in a REPL or a test, running a query against a freshly created database, the first minute of use.
- **The experience.** `pg.rows(sql)` returns a list of dicts; `pg.execute(sql)` returns the command tag and row count; `pg.transaction()` yields a connection with commit on success and rollback on error; `pg.psql(sql)` returns the raw text when a user wants psql's formatting. Unsupported types are detected from the cursor description before the query runs its JSON aggregation: the wrapper falls back to per-column text decoding (or raises `UnsupportedTypeError(type_name, suggestion)` when even that cannot represent it). Edge cases: an empty result (`[]`, not None), duplicate column names (last wins, stated), NULL versus empty string preserved, a multi-statement string (refused with "one statement at a time"), a very large result (suggests the streaming cursor J-DAT-06).
- **Acceptance criteria.** Rows come back as dicts; a type without a JSON cast fails with a named error, never a traceback.
- **The metric and target.** Dicts returned: 100%; tracebacks for unsupported types: 0.
- **Non-goals.** Does not replace a driver for high-throughput OLTP and does not ORM.
- **Technical design.** `psql --csv`/JSON or the DBAPI connection; type OIDs from the cursor description joined with `pg_type`; a decoder per OID family.
- **Open questions.** Should the fallback be text always, or binary where available?

## J-DAT-34 Take an incremental backup and know the chain restores

- **The problem, with evidence.** `pg_basebackup --incremental` needs WAL summaries covering the earlier backup's start LSN; `pg_combinebackup` rebuilds the chain and `pg_verifybackup` checks it (archived basebackup page). A chain that has never been combined can be broken in ways each piece hides.
- **The user and the moment.** An operator on a large database where full backups are too slow, deciding whether to trust a chain.
- **The experience.** `pg.backup(kind="incremental")` takes the incremental and records it in a chain manifest; `pg.verify_chain(chain, drill=True)` combines it, verifies it, and (with drill) restores the combined backup into a scratch cluster and runs a probe. Edge cases: WAL summaries expired (the chain cannot be taken - named, not silently a full backup), checksum state changed since the anchor (refused with "take a new full backup"), a missing intermediate (the manifest names it), disk for the combined copy (checked before copying).
- **Acceptance criteria.** An incremental backup is taken, the chain is combined, and a restore of the combined backup answers.
- **The metric and target.** Chains that restore: 100%; silent fallback to a full backup: 0.
- **Non-goals.** Does not manage retention (J-DAT-21) and does not stream to remote storage.
- **Technical design.** `pg_basebackup --incremental=<manifest>`, `summarize_wal=on`, `pg_combinebackup`, `pg_verifybackup`; a manifest file per chain with LSNs and checksum state.
- **Open questions.** How long can a chain be before combining costs more than a full backup?

## J-DAT-21 Keep only useful backups without breaking chains

- **The problem, with evidence.** Backups are anchors for incrementals and for WAL replay; deleting by date can break a chain that later restores would need (the basebackup and PITR pages describe the dependency).
- **The user and the moment.** An operator whose archive directory filled the disk.
- **The experience.** `pg.prune_backups(keep_days=N, keep_last=K, dry_run=True)` returns what would be deleted and what would be kept and why (a chain anchor needed by a kept incremental, a backup being restored, the only backup before a retained change). With `dry_run=False` and `confirm=True` it deletes only the safe set and prints the freed bytes. Edge cases: all backups inside the window (nothing deleted), a chain whose anchor is older than the window but needed (kept, said), a backup referenced by a restore in progress (refused).
- **Acceptance criteria.** Old backups beyond a policy are removed only when no retained incremental depends on them.
- **The metric and target.** Kept chains that still restore: 100%; deleted anchors needed later: 0.
- **Non-goals.** Does not decide the policy for the user and does not delete WAL needed by a retained chain.
- **Technical design.** A dependency graph from manifests (anchor → incrementals → WAL range); policy as a filter over it; dry-run by default.
- **Open questions.** Should the policy be a config file in the server's runtime directory?

## J-DAT-28 Find the exact recovery target before the bad change

- **The problem, with evidence.** Recovering from a mistake means choosing a time or LSN just before it. Guessing and re-restoring is slow and can overshoot (the archived PITR page describes the recovery target and timelines).
- **The user and the moment.** An operator who dropped a table or deleted rows an hour ago.
- **The experience.** `pg.find_recovery_target(since=..., until=..., probe="select to_regclass('public.orders')")` scans the WAL in the archive (pg_waldump or the wrapper's own parser), lists candidate transactions with time, LSN, xid and the statement text where available, and for each candidate shows what the probe would return after replaying to it (by performing a scratch restore per candidate, or by reasoning over the WAL). The result is a ranked list with the recommended target. Edge cases: no WAL for the window (said), the probe never changes (no target found - the operator's probe is wrong), many candidates (bounded by a limit with the count), a candidate inside a transaction (excluded, explained).
- **Acceptance criteria.** Candidate targets are shown from WAL/archive contents with what happened around them, and one can be chosen for restore.
- **The metric and target.** Chosen target before the bad change: 1 of 1 on a staged scenario; restores needed per recovery: 1.
- **Non-goals.** Does not restore (J-DAT-32) and does not parse WAL formats it does not know (named).
- **Technical design.** `pg_waldump` output or a small WAL reader; the probe is executed on a scratch restore (reusing J-DAT-32's drill).
- **Open questions.** Is scanning the WAL affordable for a week-long archive?

---

## J-SRV-17 Run clusters of different versions side by side

- **The problem, with evidence.** A wheel upgrade changes the bundled PostgreSQL major. A data directory from the old version refuses to start under the new binaries (and vice versa), and today the user discovers this as a cryptic start failure. pg_upgrade needs both binary trees (archived pg_upgrade page).
- **The user and the moment.** A developer who upgraded the wheel while a project's data directory was created by the previous one.
- **The experience.** `pg.version_of(pgdata)` reports the cluster's `PG_VERSION` and whether this wheel's binaries can run it (`same major`, `older (upgrade needed)`, `newer (downgrade impossible - restore instead)`). `get_server()` on a mismatched directory raises `ClusterVersionMismatch(found, bundled, action)` before touching it, and `pg.upgrade_plan()` names the binaries needed. `get_server(allow_other_version=True)` starts it with the other binaries if they are present on the machine (`PG_OLD_BINDIR`-style). Edge cases: a directory with no PG_VERSION (not a cluster - J-SRV-20's case), a catalog-only directory, Windows path differences.
- **Acceptance criteria.** Both versions run from their own binaries, and a planned upgrade path is named with its binaries.
- **The metric and target.** Wrong-binary starts refused: 100%; version detection correct on a corpus of data directories: 100%.
- **Non-goals.** Does not download old binaries (the wheel carries one version) and does not upgrade (J-DAT-30).
- **Technical design.** Read `PG_VERSION`; compare the major with `build_info()`; locate other binaries by an explicit env var or a recorded path.
- **Open questions.** Should the wheel ship the previous major as an optional extra for upgrades?

## J-DAT-27 Know the archive command cannot corrupt the archive

- **The problem, with evidence.** An archive command that overwrites an existing file, or returns zero when it failed, loses WAL silently: PostgreSQL then recycles the segment (archived PITR page, explicitly). The mistake is easy and invisible until a restore.
- **The user and the moment.** An operator configuring `archive_to` (or inheriting a command from a tutorial).
- **The experience.** `pg.check_archive_command(cmd)` runs the command twice in a sandbox against the same source file: the first writes, the second must refuse (non-zero or unchanged content); a deliberately failing source must return non-zero. It reports per property: `refuses overwrite`, `nonzero on failure`, `quotes paths`, with the observed exit codes. `archive_to` refuses to enable a command that fails the check unless `force=True` records the risk. Edge cases: the command writes elsewhere (the sandbox path is what is tested), a command that always returns 0 (reported, not trusted), a command needing a shell feature (run through the shell as the server would).
- **Acceptance criteria.** The command is checked for overwrite refusal and a nonzero exit on failure, and a test simulates both.
- **The metric and target.** Unsafe commands refused: 2 of 2 simulated (overwrite, always-zero).
- **Non-goals.** Does not repair an archive already corrupted (J-DAT-33 reports gaps).
- **Technical design.** A temp directory, a fake `%p`/`%f` expansion, two runs, content hashes before and after.
- **Open questions.** Should the check also run periodically against the live archive?

## J-EXT-18 Find rows despite typos

- **The problem, with evidence.** `LIKE '%x%'` misses typos and cannot use an index; pg_trgm provides trigram similarity with GIN/GiST index support (archived pg_trgm page).
- **The user and the moment.** A user typing a name into a search box, with one letter wrong.
- **The experience.** `pg.fuzzy_search(table, column, term, threshold=...)` returns rows ranked by `similarity()`, with the threshold chosen from the score distribution of the candidates (reported) and a GIN trigram index created if absent (`create_index=True`). Edge cases: short terms (< 3 chars - trigrams useless, falls back with a note), a column with no index (offers to create it, measures the difference), a term matching everything (threshold raised, said).
- **Acceptance criteria.** Fuzzy matches are returned ranked by similarity, with a threshold named.
- **The metric and target.** Recall of typo'd queries against an exact-match ground truth: measured and reported; index used: yes.
- **Non-goals.** Does not replace full-text search and does not change the column type (J-SRV-10's collation is the other route).
- **Technical design.** `set_limit`/`similarity`, `%` operator with a GIN index, `EXPLAIN` to prove it.
- **Open questions.** Is a per-query threshold better than a per-column one?

## J-TST-24 Generate edge-case data instead of hand-writing three examples

- **The problem, with evidence.** Hand-written test rows cover what the author imagined; property-based testing generates inputs and shrinks a failure to a minimal example (archived Hypothesis docs).
- **The user and the moment.** A developer writing a test for a SQL constraint or a helper that must hold for any input.
- **The experience.** `@pg_property` (a pytest marker) runs a test body with generated values typed by the column or the annotation, seeds the database with them inside a rolled-back transaction, and on failure prints the shrunk example as a reproducible seed and as an INSERT statement. Edge cases: an unshrinkable value (the raw example is shown), a database error (classified as a failure with the SQL), a generator that violates the schema (the property fails with the constraint name, which is the point).
- **Acceptance criteria.** A property test runs generated inputs, and a counterexample is shrunk to a minimal failing row.
- **The metric and target.** Counterexamples shrunk to minimal rows: 1 per failure; flaky generated tests: 0 (seeded).
- **Non-goals.** Does not replace example-based tests and does not generate data for production.
- **Technical design.** Hypothesis strategies derived from `information_schema` types; a fixture that wraps each example in a savepoint (J-TST-05).
- **Open questions.** Which strategies are safe for every column type (e.g. money, ranges, arrays)?

---

## J-EXT-01 Know which extensions this build carries and turn one on

- **The problem, with evidence.** A wheel carries 57 extensions (57 `.control` files counted in `pginstall`), but the user sees only what they guess, and a failed `CREATE EXTENSION` gives one error at a time.
- **The user and the moment.** A developer who wants PostGIS or pgvector and does not know whether this build has it.
- **The experience.** `pg.list_extensions()` returns dicts `{name, version, installed, enabled_in_this_db, description}`; `pg.create_extension("postgis")` creates it in the current database and verifies it by reading `pg_extension`, returning the version; `pg.installed_extensions()` lists what this database has. Edge cases: an extension present in the tree but failing to load (the error names the library), an extension needing a shared-library preload (reported with the setting to add), two databases with different sets (the report is per database and says which), an extension already enabled (idempotent, with the version).
- **Acceptance criteria.** The extension is listed, created, and reported installed with its version.
- **The metric and target.** Extensions listed: 57; create-and-verify success: 100% of enabled.
- **Non-goals.** Does not build extensions the wheel lacks and does not upgrade them (J-EXT-04).
- **Technical design.** `pg_available_extensions` joined with `pg_extension` and the control files on disk; `CREATE EXTENSION IF NOT EXISTS` then a read-back.
- **Open questions.** Should `create_extension` accept a version and a schema?

## J-TST-01 Use PostgreSQL in pytest with no setup

- **The problem, with evidence.** A test suite that needs a database usually asks the developer to install PostgreSQL, start it, and set an environment variable; pytest-postgresql, the incumbent, needs an installed server or a Docker one.
- **The user and the moment.** `pip install` then the first `pytest` with a `pg` fixture in the signature.
- **The experience.** The plugin registers `pg` (a Server), `pg_uri`, `pg_database` (a fresh database per test, cloned from a template) and `pg_conn` (a DBAPI connection), with CLI options for the data directory, cleanup mode, extensions, port and host. Edge cases: no writable temp dir (a named error), a test that leaves a transaction open (rolled back at teardown with a warning), a crash of the server mid-test (the next test gets a fresh one and the log path is reported), `-p no:postgres_embedded` (the fixtures are absent, stated by pytest itself).
- **Acceptance criteria.** Fixtures hand the test a connection, a URI and a database, and options configure the server.
- **The metric and target.** Seconds to a first test database: measured and bounded; setup failures: 0 on a clean machine.
- **Non-goals.** Does not assert application behaviour and does not replace pytest-django's settings management (J-TST-06 wires it).
- **Technical design.** A session-scoped process fixture, a function-scoped database fixture cloning a template (J-DAT-22), and the refcounted server from the runtime.
- **Open questions.** What default cleanup mode should tests get (auto) versus interactive use?

## J-SRV-16 Keep each server's sockets apart and clean up orphans

- **The problem, with evidence.** The Unix socket path has a length limit (~104-108 chars on macOS/Linux); a long tmp path fails with "socket path too long", and two servers can collide on one socket directory. The server setting is documented (`unix_socket_directories`).
- **The user and the moment.** A developer running two test workers or two apps, or a machine where `/tmp` is deeply nested.
- **The experience.** Each server gets a short socket directory under the runtime dir (or `/tmp/pg-<hash>` when that path would be too long), with an owner file recording pid, data dir and start time. `pg.socket_dirs()` lists them with their owners; `pg.clean_socket_dirs(confirm=True)` removes only directories whose owner is dead. Edge cases: a dead owner with a live postmaster of another server (reported, not removed), a directory without an owner file (reported as unknown, removed only with a flag), Windows (TCP only, stated).
- **Acceptance criteria.** Each server has its own socket directory, and orphaned directories from dead servers are identified and removable.
- **The metric and target.** Orphan directories found after a kill: 1 of 1; socket collisions: 0.
- **Non-goals.** Does not change the server's port choice (J-SRV-30) and does not delete a live server's directory.
- **Technical design.** `unix_socket_directories` per server; a hash of the data dir as the short name; an owner file.
- **Open questions.** Where on Windows should the equivalent runtime state live?

## J-DAT-06 Stream a huge result without holding it in memory

- **The problem, with evidence.** `rows()` materialises the whole result; a million-row export is a memory spike or an OOM. PostgreSQL's DECLARE cursor fetches in batches (archived DECLARE page), and psycopg exposes server-side cursors.
- **The user and the moment.** A developer exporting a large table or processing rows one by one.
- **The experience.** `for row in pg.stream(sql, batch=1000):` yields dicts in bounded batches inside a transaction (the server closes the cursor on error), with `stream.columns` available before the first row. Edge cases: a query error mid-stream (the exception carries the rows already delivered), the consumer stopping early (the cursor is closed, the transaction rolled back), a write inside the loop (a second connection is needed - explained), `batch` too large (memory measured and reported).
- **Acceptance criteria.** Rows arrive in bounded chunks and memory stays flat.
- **The metric and target.** Peak RSS while streaming M rows: flat within 10% of the batch size's expectation.
- **Non-goals.** Does not parallelize a query and does not cache rows.
- **Technical design.** `DECLARE ... CURSOR` plus `FETCH FORWARD n` (or psycopg's named cursor), inside a transaction, with a context manager that closes on exit.
- **Open questions.** Should the default batch be sized from the row width?

---

## J-DAT-13 Restrict rows by role without hand-writing every WHERE clause

- **The problem, with evidence.** Multi-tenant or multi-role access is enforced today by WHERE clauses in every query; one forgotten clause leaks rows. PostgreSQL's row security (archived RLS page) enforces policies in the server, but the user must write each policy and remember FORCE for the owner.
- **The user and the moment.** A developer adding a second role to an app that already queries a table.
- **The experience.** `pg.enable_rls(table, column="tenant_id", roles=["app"])` enables RLS, forces it for the owner, and creates select/insert/update/delete policies comparing the column with `current_setting('app.tenant', true)`; `pg.set_tenant(value)` sets the session value; `pg.rls_matrix(table, roles)` returns a role x verb table of visible row counts for a seeded dataset. Edge cases: a table without the column (refused, naming it), an existing policy (kept, listed), a superuser bypass (documented, and the matrix shows it), a policy that references a missing setting (rows disappear - the matrix catches it as 0).
- **Acceptance criteria.** RLS is enabled with policies for select/insert/update/delete and a test per role proves the filter.
- **The metric and target.** Policy verbs covered: 4 of 4; rows visible per role in the matrix: exactly as seeded.
- **Non-goals.** Does not manage roles (J-SRV-27) and does not decide the tenant model.
- **Technical design.** `ALTER TABLE ... ENABLE/FORCE ROW LEVEL SECURITY`, `CREATE POLICY ... USING/WITH CHECK`, a `set_config` per session.
- **Open questions.** Is `current_setting` per connection the right mechanism under a connection pool?

## J-EXT-06 Choose the right vector index for my data size and query pattern

- **The problem, with evidence.** pgvector offers IVFFlat and HNSW; HNSW has better speed-recall but slower builds and more memory (archived pgvector page), while pgvectorscale adds DiskANN for larger sets. A wrong choice is a slow query or a long build.
- **The user and the moment.** A developer whose vector table crossed the size where exact search became slow.
- **The experience.** `pg.vector_index_advisor(table, column, k=10)` samples queries, measures exact search, then builds a candidate index (HNSW with defaults, or IVFFlat with lists ~ sqrt(rows), or suggests DiskANN when pgvectorscale is present) on a scratch copy, measures recall@k and p95 latency for each, and returns a recommendation with the numbers and the parameters. Edge cases: a table too small for ANN (recommends exact), no scratch space (measures on the real table in a transaction and rolls back), a dimension mismatch (refused).
- **Acceptance criteria.** A recommendation with reasoning and a measured recall/latency comparison.
- **The metric and target.** Recall@k at fixed k for the recommended index versus exact: measured and stated; p95 latency reported.
- **Non-goals.** Does not build the index for the user without confirmation, and does not tune beyond the measured candidates.
- **Technical design.** `EXPLAIN ANALYZE` on sample queries, `CREATE INDEX` in a transaction or a scratch copy, recall computed against exact ordering.
- **Open questions.** How many sample queries are enough for a stable recall estimate?

## J-TST-29 Fail the build when a query gets slower, not when it is slow

- **The problem, with evidence.** A regression is relative: a query that takes 200 ms may be fine or terrible depending on the baseline for that machine. pytest-benchmark times over repetitions and reports statistics (archived docs), but the baseline and the comparison are the user's work.
- **The user and the moment.** A developer changing a hot path, before merging.
- **The experience.** `@pytest.mark.pg_bench(baseline=".bench/pg.json")` runs the query N times, compares the median and p95 with the stored baseline (per machine class, keyed by CPU and PG version), and fails when the regression exceeds a stated factor (default 1.25) with noise accounted (the confidence interval must not overlap the baseline). `--pg-bench-update` records a new baseline deliberately. Edge cases: no baseline (records it, does not fail), a machine class mismatch (skips with a reason), a query that varies wildly (reports the variance and fails on instability, not on a false regression).
- **Acceptance criteria.** A benchmark runs, statistics are compared with a stored baseline, and a regression beyond the noise fails.
- **The metric and target.** p95 per guarded query versus baseline; false positives across three identical runs: 0.
- **Non-goals.** Does not profile or explain the query (J-DAT-15) and does not run in production.
- **Technical design.** pytest-benchmark's statistics or a small local timer, a JSON baseline keyed by machine, a tolerance with an interval test.
- **Open questions.** Should the baseline live in the repository (shared) or per machine?

## J-DAT-26 Run a warm standby of my local database for read queries

- **The problem, with evidence.** Readers compete with writers on one server. PostgreSQL can stream WAL to a standby made from a base backup (archived PITR page describes the warm standby). Setting it up needs base backup, recovery configuration, and a start with hot_standby.
- **The user and the moment.** A developer or small operator with a read-heavy app and a laptop with one server.
- **The experience.** `pg.standby(pgdata2, port=...)` creates a standby from the primary's base backup, configures streaming (or archived WAL when streaming is unavailable), starts it read-only, and returns a handle with `lag_bytes()` and `wait_catch_up(timeout)`. `standby.promote()` makes it writable (confirm=True). Edge cases: the primary unreachable (falls back to archive replay, said), the standby behind (lag reported), the standby's own disk full (named), two standbys (each own dir/port).
- **Acceptance criteria.** A standby from a base backup streams WAL, stays current, and serves read-only queries.
- **The metric and target.** Lag in bytes/seconds while serving reads; read queries answered on the standby: 1.
- **Non-goals.** Does not provide HA failover (Patronis' job), and does not split reads automatically in the app.
- **Technical design.** `pg_basebackup`, `primary_conninfo`, `standby.signal`, `hot_standby=on`, a port and socket per standby.
- **Open questions.** Should a read-query helper route automatically, and by what rule?
