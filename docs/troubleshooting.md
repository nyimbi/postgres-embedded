# Housekeeping and troubleshooting

**Moving a data directory.** A stopped cluster can move with one call:

```python
postgres_embedded.move_pgdata("/srv/app/pgdata", "/mnt/bigdisk/pgdata")
```

On one filesystem it is a rename. Across filesystems it copies (keeping
symlinks, modes and, as root, owners), fsyncs, compares file lists and sizes,
checks every page checksum with `pg_checksums` when the cluster has them
(`verify=False` skips that read), and only then deletes the source; a failed
copy leaves the source untouched and no partial destination. It refuses a
running or open cluster, a non-empty destination, a destination inside the
source or under the throwaway root (where `reap()` would delete it), and a
tablespace stored inside the cluster. If `postgresql.auto.conf` mentions the
old path, for example an archive directory inside it, it logs a warning so you
can update that setting.

**Credentials in errors and logs.** Passwords never appear in an exception or
a log line this package writes: command lines are redacted (URI passwords and
`password=`/`PGPASSWORD=`/`token=` values) before they are logged or attached to
`PsqlError.cmd`, and `set_password()` turns off statement logging for its own
command so PostgreSQL does not record the failing `ALTER ROLE` in the server
log. `get_uri()` and `get_dsn()` still return a working connection string, by
design. If you enable `log_statement = 'all'` yourself, PostgreSQL will log the
statements you send, passwords included; that is your setting, not this
package's.

**A start that fails.** `ServerStartError` carries `.phase` (`initdb`,
`start` or `readiness`), `.cause` and `.action`, and its message states all
three. The cause is classified from the server log and the pg_ctl output:
permissions, port in use, stale pid or live postmaster, shared memory
exhausted, missing binaries. `blockers(pgdata=..., port=...)` lists what would
stop a start (a running postmaster, a stale `postmaster.pid`, a socket lock, a
busy port) with the safe action for each; it changes nothing.

**Environment checks.** `doctor()` runs the checks that explain most setup
failures and returns one dict per check, with keys `check`, `status` (`ok`,
`warn` or `fail`), `detail` and `hint`:

```python
for item in postgres_embedded.doctor(start=True):    # start=False skips the throwaway server
    print(item["status"], item["check"], item["detail"])
```

The checks cover: the bundled binaries running and agreeing on a version;
timezone data; socket path length; System V shared-memory segments against the
limit (32 on macOS); stale throwaway servers; free space in the temp directory;
privileges (root, or Administrator on Windows); psql line editing; and the initdb
cache. With `start=True` it also starts a throwaway server and creates the
`vector` and `postgis` extensions. From the shell, `python -m postgres_embedded
--doctor` prints a table, and `--json` prints JSON:

```
OK    binaries           PostgreSQL 18.6 at ...
WARN  stale servers      4 throwaway server(s) outlived their process
      hint: postgres_embedded.reap() stops and deletes them
```

**Leftover throwaway servers.** A process killed with `SIGKILL` cannot clean
up, and its server keeps running. List and remove them:

```python
postgres_embedded.stale_servers()      # [{'pgdata': ..., 'pid': ..., 'running': True, 'size_mb': ...}]
postgres_embedded.reap(dry_run=True)   # what reap() would stop and delete
postgres_embedded.reap()
```

Only clusters under the package's temp root whose every holder is dead count
as stale; named data directories are never touched.

**Shared memory exhaustion on macOS.** macOS allows 32 System V shared memory
segments for the whole machine, and each postmaster uses one. Killed servers
leak theirs, and new servers then fail with `could not create shared memory
segment: No space left on device`. `postgres_embedded.reap_shared_memory()`
marks segments with no attached process for removal; this repository's test
suite calls it at session start and end, and yours can too. `ipcs -m` shows the current count.

**`NotBuiltError`.** The package was installed from source without building
the binaries. Use a release wheel, or run `make` first.

**Unix socket path too long.** A deep data directory can exceed the socket
length limit. The package falls back to the per-user runtime directory
automatically; pass `socket_dir=` to choose the location yourself.

**Windows, running as Administrator.** PostgreSQL's tools re-launch themselves
with a restricted token in which the Administrators group is deny-only. Since
CPython 3.12.4, `tempfile.mkdtemp()` on Windows creates directories reachable
only through owner, SYSTEM and Administrators, so under an Administrator
account the binaries cannot see them:

```
initdb: error: program "postgres" is needed by initdb but was not found in the same directory as "initdb"
```

Keep the package and data out of `mkdtemp()` trees, or grant your user an
explicit entry: `icacls <dir> /grant "%USERNAME%:(OI)(CI)F" /T`. Regular
accounts are unaffected, and an ephemeral `get_server()` creates its directory
with `mkdir` to avoid this.

**Errors.** Everything the package raises on its own account derives from
`postgres_embedded.EmbeddedPostgresError`:

| exception | raised when |
|---|---|
| `NotBuiltError` | the binaries are missing from the installed package |
| `UpgradeRequiredError` | the data directory belongs to a different PostgreSQL major |
| `ExtensionNotBundledError` | `create_extension` names something the wheel does not carry |
| `PortInUseError` | the requested TCP port is taken |
| `BackupVerificationError` | `verify_basebackup` found a damaged or incomplete base backup |
| `PsqlError` | a `psql()` statement fails (also a `subprocess.CalledProcessError`) |
| `MigrationError` | an applied migration file has changed since it ran |

Invalid arguments raise `ValueError`; a failed server binary raises
`subprocess.CalledProcessError` with its output. For a bug report, include
`postgres_embedded.build_info()` and `pg.log_tail(100)`.
