# Changelog

All notable changes to this project. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## Unreleased

### Changed (behaviour)

- New clusters default to PostgreSQL's builtin C.UTF-8 locale (code-point collation that no OS or glibc upgrade can change); `locale='inherit'` restores the previous behaviour. Existing clusters are unaffected.
- `psql()` raises `PsqlError` on SQL errors by default (`on_error_stop=True`); `on_error_stop=False` restores the previous behaviour. `PsqlError` subclasses `subprocess.CalledProcessError`.
- The durable profile no longer forces `locale='C'`.

### Added

- Incremental base backups: `basebackup(incremental=...)`, `combine_backups()`, `verify_basebackup()`, `BackupVerificationError`.
- `move_pgdata()` moves a stopped cluster (rename, or a verified copy across filesystems).
- `jobs=` for parallel `dump()` and `restore()`.
- `migrate()` applies SQL migration files once each, safely under concurrency; `MigrationError`.

### Fixed

- As root, clusters written by root-run tools (pg_basebackup, pg_combinebackup, copies) are handed to the server user when opened.
- `restore_to_point()` and `archive_to()` work when running as root.
- `basebackup()` no longer copies the source server's socket lock file into the backup.

## 18.6.4 (2026-12-18)

- First release under the `postgres-embedded` name: PostgreSQL 18.6 with 57 extensions, six wheels on GitHub Releases.
