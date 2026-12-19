# Changelog

All notable changes to this project. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## 18.6.5 (unreleased)

### Changed (behaviour)

- New clusters default to PostgreSQL's builtin C.UTF-8 locale (code-point collation that no OS or glibc upgrade can change); `locale='inherit'` restores the previous behaviour. Existing clusters are unaffected.
- `psql()` raises `PsqlError` on SQL errors by default (`on_error_stop=True`); `on_error_stop=False` restores the previous behaviour. `PsqlError` subclasses `subprocess.CalledProcessError`.
- The durable profile no longer forces `locale='C'`.

### Fixed
- `get_uri(database=...)`, and every method that forwards to it, accepts a `Database` object as well as a name.

### Added
- Every extension recipe now runs standalone (`python examples/recipes/extensions/<name>/recipe.py`) with its own imports and entry point; the AGE recipe grew from a two-hop walk to a full graph lifecycle (labels, aggregation, variable-length traversal, property filter, update, detach delete).
- Credential redaction: `psql()`'s `PsqlError` and the generated command callables no longer carry a password in `.cmd` or in log lines (`utils.redact`, `utils.redact_args`), and `set_password()` suppresses statement logging for its own command, which PostgreSQL would otherwise write to the server log when it fails.
- `ServerStartError` (a `RuntimeError`): a failed init, start or readiness now names the phase (`initdb`, `start`, `readiness`), the cause class (permissions, port in use, stale pid or live postmaster, shared memory exhausted, missing binaries) and the next action, instead of relaying `CalledProcessError` with the postgres argument list.
- `blockers(pgdata=None, port=None)`: a read-only report naming what would stop a start (live postmaster, stale `postmaster.pid`, socket lock, busy port, orphaned throwaway clusters) with the exact safe action. `doctor()` gained a `blockers` check.
- Every extension recipe now has its own directory with a `README.md` (what the extension is, when to use it, a step-by-step account of the recipe, gotchas) and a `recipe.py` with step-by-step comments. Recipes can set `CONFIG` for server settings; `pg_logicalinspect` now runs against a logical server.
- `pip install git+https://...` now works: the build downloads the release wheel for the platform, verifies it against its RECORD and unpacks the binaries. `POSTGRES_EMBEDDED_BINARIES_URL` and `POSTGRES_EMBEDDED_NO_FETCH=1` control it.

- Incremental base backups: `basebackup(incremental=...)`, `combine_backups()`, `verify_basebackup()`, `BackupVerificationError`.
- `move_pgdata()` moves a stopped cluster (rename, or a verified copy across filesystems).
- `jobs=` for parallel `dump()` and `restore()`.
- `migrate()` applies SQL migration files once each, safely under concurrency; `MigrationError`.
- `branch()` copies a database, cloning its files where the platform allows.
- pytest options `--pg-migrations=DIR` and `--pg-template-sql=PATH`; each test database is a branch of the template.
- `profile="test"` for throwaway test clusters (no fsync, `initdb --no-sync`).
- initdb cache: throwaway clusters are copied from a cached initialised cluster; `clear_initdb_cache()`.
- `copy_in()`, `copy_out()` and `df()` load and read data without a driver.
- `doctor()` and `python -m postgres_embedded --doctor` check the environment.
- `python -m postgres_embedded --shell` runs the bundled psql on the terminal against a cluster.
- psql line editing and history on Linux and macOS.
- `restore(single_transaction=, no_owner=)`.
- Framework recipes for SQLAlchemy, Alembic, Django and FastAPI in `examples/recipes/`.
- A tested recipe for each of the 57 bundled extensions in `examples/recipes/extensions/`, with a test that fails when an extension has none.
- Documentation site built with MkDocs and published on Read the Docs.

### Fixed
- Windows wheel: `CREATE EXTENSION postgis` failed with a syntax error because PostGIS's extension scripts began with an ESC byte instead of `\echo`. The build now repairs them, and a test rejects control characters in any extension script. `doctor()` found this on the Windows CI lane.

- As root, clusters written by root-run tools (pg_basebackup, pg_combinebackup, copies) are handed to the server user when opened.
- `restore_to_point()` and `archive_to()` work when running as root.
- `basebackup()` no longer copies the source server's socket lock file into the backup.
- Windows: a server start no longer stalls for 30 s in crash recovery; the server log moved beside the data directory (`<pgdata>.server.log`).
- `psql()` handles non-ASCII SQL on Windows (client encoding is UTF-8).
- `verify_basebackup()` works on backups of a server whose socket is inside pgdata (running as root on Linux).
- `_fsync` on Windows.

## 18.6.4 (2026-12-18)

- First release under the `postgres-embedded` name: PostgreSQL 18.6 with 57 extensions, six wheels on GitHub Releases.
