# How the server lifecycle works

## One shared throwaway server per process

`get_server()` with no data
directory returns the *same* server on every call in a process, so two
libraries that each embed PostgreSQL do not start two postmasters.
`get_server(isolated=True)` gives a call a private throwaway cluster.

## Handles are counted across processes

Each data directory has a file lock
and a `.handle_pids.json` list of the processes holding it. A second process
calling `get_server(same_path)` attaches to the running server instead of
starting another. The server stops (or is deleted) only when the last live
holder closes; holders that died without closing are pruned by PID check, so a
killed process does not pin the server forever.

## `cleanup_mode` decides what happens at the end

| mode | effect when the last handle closes |
|---|---|
| `'auto'` (default) | `'delete'` for a throwaway server, `'stop'` when you named a directory |
| `'stop'` | server stopped, data kept |
| `'delete'` | server stopped, directory removed |
| `None` | server left running |

## The data directory is checked before it is touched

It is created if
missing and set to `0700` on POSIX. A non-empty directory that is not a
PostgreSQL data directory, or one created by a different PostgreSQL major,
raises (`UpgradeRequiredError` for the latter) instead of being initialised
over.

## Transport

On Linux and macOS the server listens on a Unix socket only, no
TCP port, so nothing appears on the network and ports never collide. The socket
goes in the data directory, or in the per-user runtime directory when that path
would exceed the Unix socket length limit (about 104 bytes). On Windows it
listens on `127.0.0.1` at a free port. Pass `host=` to add TCP (see
[Server settings](settings.md)).

## Running as root

PostgreSQL refuses to run as root. When the Python process
is root (common in CI containers), the package creates a system user
`postgres_embedded` and runs every server binary as that user, handing it the
data directory, the base-backup copies `restore_to_point` makes and the WAL
archive directory.

## Settings are fixed per open server

Asking `get_server()` for different
`config=` on a server that is already open raises, rather than silently
returning a server with the old settings. Close every handle first, or use
`pg.reconfigure()`.

## Throwaway clusters start fast

A throwaway cluster (`get_server()` with no data directory) is copied from a
cached, freshly initialised cluster instead of running `initdb` each time. The
copy uses `cp -c` (an APFS clone) on macOS, `cp --reflink=auto` on Linux and
`shutil.copytree` elsewhere. A warm start took 0.73 s against 1.28 s cold on
macOS arm64.

The cache lives in the user cache directory (`~/Library/Caches/postgres-embedded`
on macOS, `~/.cache/postgres-embedded` on Linux), mode `0700`. Set
`POSTGRES_EMBEDDED_CACHE_DIR` to move it. It keeps one entry of about 38 MB per
configuration, keyed by the binaries and the initdb arguments; entries from other
package versions are deleted when a new one is built. The cache is not used when
a password is given, when running as root, or with
`POSTGRES_EMBEDDED_INITDB_CACHE=0`. `postgres_embedded.clear_initdb_cache()`
empties it. Copies share a system identifier, which matters only for physical
backups that mix throwaway clusters.

For a test suite, `profile="test"` also turns off durability:

```python
with postgres_embedded.get_server(profile="test") as pg:    # throwaway test cluster
    ...
```

It sets `fsync`, `full_page_writes` and `synchronous_commit` off and runs
`initdb --no-sync`. A crash leaves the cluster unusable, which is acceptable for
a cluster that is deleted at exit. Use `"durable"` for a cluster you keep
and `"test"` for a throwaway one.
