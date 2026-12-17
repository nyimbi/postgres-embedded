# Plan: incremental backups, builtin locale, parallel dump, move_pgdata

Spec: `docs/specs/2026-12-18-backups-locale-move.md` (v3). Status: reviewed (v3).

All code goes in `src/postgres_embedded/postgres_server.py` unless named
otherwise, in the module's existing style (spaces, `Optional[...]`, Python
3.9 compatible). Tests go in `tests/test_embedded_postgres.py`, which is where
this repository's suite lives. Each tranche is tests first, then code, then
`pytest -x -q -k <tranche tests>`, then the full suite, then one commit.

## Validated internal APIs

Read in this session, not assumed:

- `_commands`: `pg_basebackup`, `pg_checksums` and friends are callables
  `(args, pgdata=None, **subprocess_kwargs) -> stdout`, raising
  `subprocess.CalledProcessError`; `executable(name)` gives a path. New tools
  (`pg_combinebackup`, `pg_verifybackup`) exist as generated callables but are
  not in `_ALWAYS`, so they are called through `executable()` with
  `subprocess.run`, like `checksums_enabled` does with `pg_controldata`.
- `PostgresServer._instances: Dict[Path, PostgresServer]`, popped in
  `_cleanup()`; `_lock_for(pgdata)` returns a fasteners lock keyed by path.
- `PostmasterInfo.read_from_pgdata(path)` then `.is_running()`.
- `_ephemeral_root()`, `_hand_to_system_user(path)` (method, from `1ced2c8`),
  `ensure_prefix_permissions`, `pwd` imported on POSIX only.
- PostgreSQL tools that refuse root: `initdb`, `pg_ctl`, `pg_resetwal`,
  `pg_rewind`, `pg_createsubscriber`, `postgres`. `pg_checksums`,
  `pg_combinebackup`, `pg_verifybackup` and `pg_basebackup` run as root
  (checked with `rg "geteuid\(\) == 0"` over `src/bin`).

## Tranche 0: root-owned clusters (spec section 5)

Code:
- Module function `_chown_tree(path: Path, user: str) -> None`: `os.walk`,
  `os.chown(..., follow_symlinks=False)` on every entry, after
  `ensure_prefix_permissions(path)`. `_hand_to_system_user` becomes a
  one-line call to it.
- `ensure_pgdata_inited`, root branch: after the existing top-level chown, if
  `PG_VERSION` exists and `(pgdata/'global'/'pg_control').stat().st_uid` is
  not the server user's uid, call `_chown_tree`.

Tests:
- `test_root_owned_cluster_is_handed_to_the_server_user`, `skipif` not root:
  create, stop, `os.chown` every file to 0, reopen, query.

## Tranche 1: default locale (spec section 2)

Code:
- `_locale_initdb_args(locale: Optional[str], encoding: Optional[str]) -> List[str]`,
  pure, implementing the spec table. UTF-8 test mirrors PostgreSQL's
  `clean_encoding_name`: drop non-alphanumerics, lowercase, then `utf8` or
  `unicode` (or encoding `None`, whose default is UTF-8).
- `get_server`: replace the two `--locale` lines with it. Durable profile:
  delete the `if locale is None: locale = 'C'` lines.
- Docstrings of `get_server` (locale, profile).

Tests:
- `test_locale_args_table` (pure, every row including the latin1 error).
- `test_default_cluster_uses_builtin_c_utf8`: provider `b`, locale `C.UTF-8`,
  collate `C`, `upper('é') = 'É'`.
- `test_locale_inherit_uses_libc`.
- Update `test_durable_profile_sets_what_a_long_run_needs`: also provider `b`.
- `test_initdb_locale_is_honoured` keeps passing unchanged (`'C'` is libc).

## Tranche 2: parallel dump and restore (spec section 3)

Code:
- `_validate_jobs(jobs) -> Optional[int]`.
- `dump(..., jobs=None)`, `restore(..., jobs=None)` per spec.

Tests:
- `test_parallel_dump_round_trip` (directory format, two tables, jobs=2).
- `test_parallel_dump_needs_directory_format`,
  `test_parallel_restore_refuses_sql`, `test_jobs_must_be_a_positive_int`.

## Tranche 3: incremental backups (spec section 1)

Code:
- `errors.py`: `BackupVerificationError(EmbeddedPostgresError)`; export from
  `__init__`.
- `_read_backup_label(path) -> Dict[str, str]`; `_lsn(text) -> int` (`X/Y` hex
  to `(X << 32) | Y`); `_is_incremental(path) -> bool`.
- `_remove_socket_files(path)`: unlink `.s.PGSQL.*`; reused by
  `restore_to_point`.
- `basebackup(..., incremental=None, wal_summaries=True)`: summaries check and
  enable (`show summarize_wal`; `ALTER SYSTEM` plus `pg_reload_conf()` with
  `on_error_stop=True`; poll `show` until `on`, 10 s); manifest resolution;
  `--incremental`; socket cleanup.
- `combine_backups(backups, output)`, `verify_basebackup(path)` at module
  level; export both.
- `restore_to_point`: incremental check first.

Tests:
- `test_incremental_backup_chain_combines_and_starts` (criterion 1).
- `test_basebackup_enables_wal_summaries` and `..._can_leave_them_off`.
- `test_combine_backups_needs_exactly_one_full`.
- `test_verify_basebackup_detects_a_changed_file` (rewrite `PG_VERSION`
  with the same length).
- The chain test passes the second incremental's parent as a
  `backup_manifest` path, covering both accepted forms.
- `test_combine_backups_refuses_a_non_empty_output`.
- Missing `pg_combinebackup`/`pg_verifybackup` binaries raise `NotBuiltError`
  (an unbuilt checkout), checked with `executable(name).exists()`.
- `test_restore_to_point_refuses_an_incremental`.

## Tranche 4: move_pgdata (spec section 4)

Code:
- `move_pgdata(src, dst, *, verify=True) -> Path`, export.
- `_copy_cluster(src, dst, *, verify) -> None`: copy, ownership, fsync,
  compare, checksums, cleanup on failure. Called by `move_pgdata` on `EXDEV`
  (Python maps Windows' `ERROR_NOT_SAME_DEVICE` to `EXDEV` too).
- Paths are `resolve()`d first, so a symlinked `src` moves the real directory.
- Locks: `_lock_for` both paths, acquired in sorted string order so two
  concurrent moves cannot deadlock.
- POSIX only: directory fsync and `os.chown`; skipped on Windows.
- Failure cleanup removes `dst` only if this call created it or it was the
  empty directory the caller supplied (recreated empty in that case).

Tests:
- `test_move_pgdata_same_filesystem`.
- `test_copy_cluster_produces_a_working_cluster` (calls `_copy_cluster`
  directly, then `get_server(dst)`).
- `test_copy_cluster_failure_leaves_source_intact` (non-root: an unreadable
  file in `src`).
- One test per refusal (8). Refusal 3 (running, not open here):
  `get_server(path, cleanup_mode=None)`, leave the block (handle closed, server
  still running), assert the refusal, then stop it by reopening with
  `cleanup_mode='stop'` and leaving. Refusal 4: a stopped cluster whose
  `.handle_pids.json` holds `[os.getpid()]`.
- `test_move_pgdata_warns_about_its_old_path_in_auto_conf` (`caplog`).
- The failure test is skipped as root (root reads a `0o000` file) and on
  Windows (no POSIX modes); the root lanes still run the copy test.

## Tranche 5: documentation

README sections, `llms.txt`, docstrings; docs-qa and humanizer on the README.

## Rollback

Each tranche is one commit; `git revert <sha>` undoes it. Tranche 1 is the
only behaviour change for existing callers, so it is isolated in its own
commit.

## Review log

- v1: initial.
- v2 (round 1: correctness, coverage). Mapped every spec criterion to a test
  and found three untested behaviours (manifest-path form, non-empty output,
  auto.conf warning); fixed the UTF-8 check to PostgreSQL's own name
  normalisation; designed the refusal-3 and refusal-4 fixtures; Windows
  limits on fsync, chown and modes.
- v3 (round 2: robustness, security, performance). Symlinked `src`; lock
  ordering against deadlock; failure cleanup only of what this call created;
  `NotBuiltError` for missing tools; confirmed the poll after
  `pg_reload_conf()` (the reload is asynchronous) and that `wal_level=minimal`
  surfaces through pg_basebackup's own error; `_chown_tree` cost bounded by
  one `stat` per open.
