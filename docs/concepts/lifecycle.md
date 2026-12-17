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
