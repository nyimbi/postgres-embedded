# Spec: incremental backups, deterministic default locale, parallel dump, moving pgdata

Status: reviewed (v3). Research and archived sources:
`docs/research/backups-locale-move/README.md`, `sources/INDEX.md`.

## Goal

Close four gaps found in the Firebird comparison. Each uses a PostgreSQL 18.6
feature the wheel already ships, so none adds a binary or a dependency.

1. Incremental physical backups, and a way to turn a chain back into a full
   backup and to verify any physical backup.
2. A default collation that no OS or glibc upgrade can change.
3. Parallel logical dump and restore.
4. Moving a stopped cluster's data directory without breaking it or the
   package's bookkeeping.

## Measured substrate

- Bundled: `pg_basebackup` (`--incremental=OLDMANIFEST`), `pg_combinebackup`,
  `pg_verifybackup`, `pg_waldump` (used by `pg_verifybackup`), `pg_checksums`.
- Spikes on 18.6 (research doc): enabling `summarize_wal` right before the full
  backup is enough for the next incremental; combine and verify succeed; the
  combined backup starts and holds post-incremental data; it carries the
  source's `.s.PGSQL.*.lock`, which had to be deleted before starting it.
  Builtin `C.UTF-8` initdb works only with UTF-8.
- pg_upgrade copies template0's locale from the old cluster, so the default
  change cannot make `upgrade()` fail on locale.
- Current API: `basebackup(directory, *, checkpoint='fast')`,
  `restore_to_point(basebackup, target_time, *, pgdata, archive_dir, timeout)`,
  `dump(path, *, database, format='custom', extra_args)`,
  `restore(path, *, database, clean, extra_args)`,
  `get_server(..., locale=None, encoding=None, profile=None, ...)` where
  `locale=None` inherits `LANG` and `profile='durable'` forces `'C'`.

## Behaviour

### 1. Incremental backups

`pg.basebackup(directory, *, checkpoint='fast', incremental=None, wal_summaries=True)`

- `wal_summaries=True` and `summarize_wal` off: run `ALTER SYSTEM SET
  summarize_wal = on` and `pg_reload_conf()` before the backup (no restart; the
  setting is reloadable), and log it at INFO. This makes every full backup a
  usable anchor for a later incremental. `wal_summaries=False` leaves the
  setting alone.
- `incremental` accepts an earlier backup directory or its `backup_manifest`
  file. Missing manifest: `ValueError` naming the path. Passed as
  `--incremental=<manifest>`.
- After the backup, delete `.s.PGSQL.*` entries copied from the source, so the
  result starts without "lock file already exists".
- WAL summaries are kept `wal_summary_keep_time` (default 10 days). An
  incremental whose parent is older fails in `pg_basebackup`; the error is
  surfaced unchanged and the docs say to take a new full backup.

`postgres_embedded.combine_backups(backups, output) -> Path`

- `backups`: an iterable of backup directories in any order. Each must hold
  `backup_label`; they are sorted by `START WAL LOCATION` (LSN, compared
  numerically). Exactly one must be full (no `INCREMENTAL FROM LSN`), else
  `ValueError` before running anything.
- `output` must not exist or be empty. Runs `pg_combinebackup <sorted> -o
  <output>` in copy mode. Returns the resolved output path, which
  `restore_to_point` and `get_server` accept directly.
- Needs no running server.

`postgres_embedded.verify_basebackup(path) -> None`

- Runs `pg_verifybackup <path>`. On failure raises
  `BackupVerificationError(EmbeddedPostgresError)` carrying pg_verifybackup's
  output. Works on full, incremental and combined backups.

`restore_to_point` on an incremental backup raises `ValueError` naming
`combine_backups`.

### 2. Default locale

| `locale=` | provider | result |
|---|---|---|
| `None` (default), encoding UTF-8 | builtin | `--locale-provider=builtin --builtin-locale=C.UTF-8 --lc-collate=C --lc-ctype=C` |
| `None`, other encoding | libc | `--locale=C` (builtin `C.UTF-8` requires UTF-8) |
| `'C.UTF-8'` or `'PG_UNICODE_FAST'` | builtin | that builtin locale; non-UTF-8 encoding raises `ValueError` before initdb |
| `'inherit'` | libc | no locale flags: the previous behaviour, from the environment |
| anything else (`'C'`, `'en_US.UTF-8'`, ...) | libc | `--locale=<value>`, unchanged |

- Rows that pass `--locale=` set every category, as before. The builtin rows
  and `'inherit'` leave `LC_MESSAGES`, `LC_MONETARY`, `LC_NUMERIC` and
  `LC_TIME` inherited from the environment; only collation and character
  classification are pinned.
- `'C.UTF-8'` means the builtin locale even on Linux, where glibc also has a
  libc locale of that name: the builtin one is the deterministic one.
- `profile='durable'` stops forcing `'C'`; the new default already is
  deterministic.
- Applies only when `initdb` runs. Existing clusters are untouched.
- This is a behaviour change for users who create new clusters and expected
  `LANG`-dependent ordering; the README states it and the next release notes
  must.

### 3. Parallel dump and restore

- `dump(..., jobs=None)`: `jobs` is `None` or an int >= 1; `jobs > 1` with any
  format but `'directory'` raises `ValueError` saying parallel dump needs
  `format='directory'`. `jobs > 1` passes `-j N`.
- `restore(..., jobs=None)`: `jobs > 1` passes `-j N` to pg_restore; with a
  `.sql` source raises `ValueError` (psql cannot parallelise).
- `jobs < 1`, a non-int, or a bool raises `ValueError`.

### 4. Moving pgdata

`postgres_embedded.move_pgdata(src, dst, *, verify=True) -> Path`

Takes the package locks for both paths first, then refuses, with
`ValueError`, before touching anything:

1. `src` has no `PG_VERSION`;
2. a server for `src` is open in this process;
3. `src`'s postmaster is running (`postmaster.pid` names a live process; the
   message says to delete a stale `postmaster.pid` only if no server is
   running, which covers a reused PID);
4. `.handle_pids.json` lists a live process;
5. `dst` exists and is not an empty directory;
6. `dst` is inside `src`, or `src` inside `dst`;
7. `dst` is under the package's throwaway root (it would be reaped);
8. a `pg_tblspc` symlink points inside `src` (it would dangle).

Then, still holding the locks:

- try `os.rename(src, dst)` (removing an empty `dst` first, which Windows
  needs); on success, done;
- on a cross-device error, copy: symlinks kept as symlinks, modes and times
  kept (`copy2`), owner and group kept when running as root, every file and
  directory fsynced; then compare the relative file list and sizes; with
  `verify=True` and data checksums on, run `pg_checksums --check` on `dst`;
  then delete `src`. Any failure deletes the partial `dst` and leaves `src`
  intact, then re-raises.
- A `postgresql.auto.conf` that mentions the old path (for example an archive
  inside the data directory) logs a WARNING naming the setting.

Returns the resolved `dst`. The cluster starts with `get_server(dst)`.
`verify=True` reads every page, so it costs time proportional to the cluster
size; the rename path needs no verification.

### 5. Root-owned clusters (found in review)

When the process is root, the server runs as `postgres_embedded`. Any tool
that writes a cluster as root (`pg_basebackup`, `pg_combinebackup`, a copy in
`move_pgdata`) leaves files the server cannot read. Opening an existing data
directory as root therefore hands the whole tree to the server user when
`global/pg_control` is not already owned by it. The check is one `stat`, so an
ordinary start does not walk the tree. This generalises the PITR fix in
`1ced2c8`; `restore_to_point` keeps its explicit call.

### Documentation

README (backups, locale, dump, troubleshooting, limitations), `llms.txt`, and
the docstrings. The README states the locale default change.

## Acceptance criteria

1. Full, then two incrementals after separate writes; `combine_backups` given
   them in reverse order produces a backup that `verify_basebackup` accepts,
   that starts with `get_server`, and holds the latest rows.
2. `basebackup` on a server with `summarize_wal` off turns it on; with
   `wal_summaries=False` it stays off.
3. `combine_backups` with no full backup, or two, raises `ValueError`.
4. `verify_basebackup` raises `BackupVerificationError` on a backup with one
   data file altered.
5. `restore_to_point` on an incremental raises `ValueError` naming
   `combine_backups`.
6. A default cluster has `datlocprovider='b'`, `datlocale='C.UTF-8'`,
   `datcollate='C'`; `locale='inherit'` gives the libc provider;
   `locale='C.UTF-8', encoding='latin1'` raises `ValueError`; the durable
   profile gives builtin `C.UTF-8`.
7. `dump(jobs=2, format='directory')` round-trips through `restore(jobs=2)`;
   `dump(jobs=2)` with the custom format raises `ValueError`; `restore(jobs=2)`
   of a `.sql` file raises `ValueError`.
8. `move_pgdata` moves a stopped cluster on the same filesystem; the cluster
   starts at `dst` with its data; `src` is gone.
9. The copy path (forced in the test) produces the same result, and a copy
   failure leaves `src` intact and no `dst`.
10. Each refusal in the list above has a test.
11. As root (CI Linux lanes), criteria 1, 8 and 9 hold: the combined and the
    copied clusters start.
12. Full suite green locally and on all six CI targets, including the root
    Linux lanes.

## Non-goals

- Scheduling, retention or cataloguing of physical backups.
- `pg_combinebackup --link`: the output would share files with the inputs, and
  starting it would corrupt them. `--clone` is deferred.
- Parallel `backup()`/`verify_backup()`: their per-database `.dump` layout
  stays as it is.
- ICU; changing `LC_MESSAGES` and the other non-collation categories.
- Tablespaces inside the data directory; cleaning up the old socket directory
  left in the runtime path.
- Moving a running server.

## Review log

- **v1 to v2 (round 1: completeness, correctness).** Added: non-UTF-8 default;
  explicit builtin names; `'inherit'` semantics; the behaviour-change notice;
  manifest-path form of `incremental`; summary retention; an error type for
  verification; stripping copied lock files (found in the spike); chain
  validation before running; refusal list for `move_pgdata` (from 2 cases to
  8); locking; root ownership; fsync; verification; partial-failure cleanup;
  Windows rename; `.sql` with `jobs`; scope of `backup()`; `--link` rejected
  with a reason.
- **v2 to v3 (round 2: scope, ergonomics, robustness).** Found that a
  combined or copied cluster is root-owned on the CI root lanes and would not
  start: added section 5 (hand over at open, one `stat`) and criterion 11.
  `move_pgdata` checks now run under the locks (race between check and move).
  Corrected the locale-category statement; stated why `'C.UTF-8'` means
  builtin; rejected `jobs=True`; stale and reused PIDs in the refusal message;
  verification cost; documentation deliverables.
