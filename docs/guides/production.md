# Running for a long time

A process that starts this once and runs for months needs things a test does
not. `profile="durable"` turns them on:

```python
with postgres_embedded.get_server("/srv/app/pgdata", profile="durable") as pg:
    ...
```

It sets log rotation (daily or 100 MB, into `pgdata/pg_log`; an unrotated log
is the ordinary way a long-lived server fills its disk), explicit `fsync`,
`full_page_writes` and `synchronous_commit`, `restart_after_crash`, data
checksums. Explicit arguments and `config=` still win. The default locale is
already deterministic, so the profile no longer changes it.

## Health and disk

```python
pg.health()
# {'running': True, 'ready': True, 'pid': 123, 'port': 5432, 'version': '19.0',
#  'uptime_seconds': 86400, 'connections': 4, 'disk_free_mb': 51234,
#  'disk_used_percent': 61.2, 'log_size_mb': 3.4}
pg.check_disk(threshold=90)    # {'path': ..., 'free_mb': ..., 'used_percent': ..., 'ok': True}
```

Cheap enough to poll. A full disk becomes a `PANIC`, and recovery needs exactly
the space that is missing, so alert on `disk_used_percent` early.

## Supervision

`restart_after_crash` recovers from a crashed backend, not from a postmaster
that was `SIGKILL`ed or OOM-killed. `supervise()` watches and restarts it:

```python
import threading
shutdown = threading.Event()
pg.supervise(interval=2.0, max_restarts=5, stop_event=shutdown,
             disk_threshold=90, on_event=print)    # emits 'restart' and 'disk_low' events
```

It is a loop inside your process, not a process supervisor: if your process
dies, nothing restarts either. Run the process under systemd, launchd or a
container restart policy for that.

## Backups that prove they restore

```python
backup = pg.backup("/srv/backups", retention=7)   # one dump per database, plus roles
pg.verify_backup(backup)                          # restores into a throwaway cluster
# {'app': 42, 'postgres': 12}                     # tables that came back, per database
pg.amcheck()                                      # pg_amcheck over tables and indexes; slow
```

Run `verify_backup` on every backup you intend to rely on: until a backup has
been restored, nobody knows whether it works.

## Point-in-time recovery

A logical backup loses everything since the last dump. Archived WAL does not:

```python
archive = pg.archive_to("/srv/wal")        # archive_mode=on via ALTER SYSTEM; restarts
base = pg.basebackup("/srv/base")          # physical base backup
# ... time passes, then a bad migration at 12:00 ...
restored = pg.restore_to_point(base, "2026-12-17 11:59:00+00",
                               pgdata="/srv/restored", archive_dir=archive)
```

`restore_to_point` copies the base backup, replays archived WAL up to the
timestamp, promotes, and returns the running restored server. Tested on Linux
and macOS; the Windows `archive_command` is written but untested.

## Incremental backups

A full base backup copies the whole cluster. An incremental one holds only
the blocks changed since an earlier backup, so frequent physical backups stay
small:

```python
full = pg.basebackup("/srv/base/mon")                        # full
tue = pg.basebackup("/srv/base/tue", incremental=full)       # changes since Monday
wed = pg.basebackup("/srv/base/wed", incremental=tue)        # changes since Tuesday

postgres_embedded.verify_basebackup(wed)     # pg_verifybackup; raises BackupVerificationError
restored = postgres_embedded.combine_backups([full, tue, wed], "/srv/restore/wed")
with postgres_embedded.get_server(restored) as pg2:    # or restore_to_point(restored, ...)
    ...
```

Incremental backups need WAL summaries reaching back to the parent backup.
`basebackup()` turns on `summarize_wal` (a reload, not a restart) before the
first backup it takes, so every full backup can start a chain; pass
`wal_summaries=False` to leave the setting alone. PostgreSQL keeps summaries
for `wal_summary_keep_time`, 10 days by default: an incremental whose parent
is older fails, and the fix is a new full backup.

`combine_backups` accepts the chain in any order (it sorts by WAL position),
needs exactly one full backup, copies rather than links so the inputs stay
usable, and needs no running server. `restore_to_point` refuses an
incremental backup and points you here. Take a new full backup after
`enable_checksums()`: `pg_combinebackup` does not recompute page checksums
across a change of checksum state.

## Data checksums

PostgreSQL 18 creates clusters with checksums on. A cluster made with
`checksums=False`, or by an older build, can gain them while stopped:

```python
postgres_embedded.checksums_enabled("/srv/app/pgdata")   # False
postgres_embedded.enable_checksums("/srv/app/pgdata")
```

## Moving to a new PostgreSQL major

The package version follows the PostgreSQL major, so when a `19.x` wheel
appears, existing data needs `pg_upgrade`, which drives both the old and the
new binaries. Keep the old wheel installed somewhere (a separate venv works):

```python
postgres_embedded.upgrade_check("/srv/app/pgdata",
                                old_bindir="/opt/pg18-venv/.../pginstall/bin")   # dry run
new_pgdata = postgres_embedded.upgrade("/srv/app/pgdata",
                                       old_bindir="/opt/pg18-venv/.../pginstall/bin")
```

It refuses a running server, a missing `old_bindir`, and a same-major
"upgrade". It copies rather than links, so the old cluster stays usable if you
abandon the attempt, matches the new cluster's checksum setting to the old one
(`pg_upgrade` requires that), and uses a short socket directory so a deep data
path cannot overflow the socket length limit. CI runs a real 17.9 to 19.0
upgrade on every push.

Upgrading the *wheel* within a major (18.6.3 to 18.6.4, say) needs no data
migration, but stop the server first: replacing binaries a running server has
mapped is undefined. The package stamps its version into
`pgdata/.postgres-embedded-version` and logs a warning when a cluster is
opened by a different one. `ALTER EXTENSION ... UPDATE` across wheel versions
is not yet tested.
