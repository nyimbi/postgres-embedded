# Research: incremental backups, builtin locale, parallel dump, moving pgdata

Date: 2026-12-18. PostgreSQL 18.6 as bundled. Sources are archived under
`sources/postgresql-18.6/` (see `sources/INDEX.md`); "spike" means a run of the
bundled binaries on macOS arm64 in this session.

## Incremental backups

- `pg_basebackup --incremental=<earlier>/backup_manifest` takes an incremental
  backup. It needs WAL summaries covering the earlier backup's start LSN to the
  new one's (`backup-incremental-excerpt.sgml`).
- Summaries come from the WAL summarizer, enabled by `summarize_wal` (default
  off, reloadable: "postgresql.conf or server command line", so `ALTER SYSTEM`
  plus `pg_reload_conf()` works). Kept `wal_summary_keep_time`, default 10 days.
- Spike: turning `summarize_wal` on immediately before the full backup was
  enough; the incremental after it succeeded. Without it: `ERROR: incremental
  backups cannot be taken unless WAL summarization is enabled`.
- An incremental backup's `backup_label` has `INCREMENTAL FROM LSN:` and
  `INCREMENTAL FROM TLI:` lines; a full one has neither. Each has
  `START WAL LOCATION: <lsn> (file ...)`.
- `pg_combinebackup FULL INCR... -o OUT` rebuilds a full backup; it rejects a
  chain in the wrong order ("is an incremental backup, but the first backup
  should be a full backup"). `--link`, `--clone`, `--copy-file-range` exist.
- Limitation: it does not recompute page checksums; a chain spanning a
  checksum-state change can produce invalid checksums. Take a new full backup
  after `enable_checksums()`.
- `pg_verifybackup` verifies full, incremental and combined backups (spike: all
  three "backup successfully verified").
- Spike sizes, 100k-row table, one row changed: full 42 MB, incremental 22 MB,
  most of it the 16 MB streamed WAL segment.
- A combined backup started and returned the post-incremental data.

Decision: `basebackup()` turns on `summarize_wal` when it is off, so the first
full backup already anchors a chain. Rejected: a separate
`enable_incremental_backups()` call, because forgetting it is only discovered
at the first incremental, when the anchor is already unusable.

## Default locale

- initdb `--locale-provider=builtin --builtin-locale=C.UTF-8` needs encoding
  UTF-8 (spike: `initdb: error: builtin provider locale "C.UTF-8" requires
  encoding "UTF-8"` with latin1).
- `C.UTF-8` (builtin) collates by code point only, so sort order never changes;
  case mapping and regex classes follow PostgreSQL's own Unicode tables,
  which change only with a PostgreSQL major
  (`charset-locale-providers-excerpt.sgml`). pg_upgrade lists objects that
  depend on them when the Unicode version changes
  (`pg_upgrade-unicode-check-excerpt.c`).
- Spike with `--lc-collate=C --lc-ctype=C` added: `datlocprovider=b`,
  `datlocale=C.UTF-8`, `datcollate=C`, `datctype=C`; `upper('éß')` = `Éß`
  (simple case mapping), `'a' < 'B'` false (code point), `'É' ~ '[[:upper:]]'`
  true.
- pg_upgrade copies template0's encoding, provider and locale from the old
  cluster into the new one (`pg_upgrade-copy-template0-locale-excerpt.c`), so a
  new default cannot make `upgrade()` fail on a locale mismatch.

Decision: default to builtin `C.UTF-8` with `LC_COLLATE`/`LC_CTYPE` = `C`.
Rejected: ICU (not built, about 30 MB per wheel); `PG_UNICODE_FAST` (full case
mapping changes string lengths under `upper()`, a surprise for a default);
keeping the inherited `LANG` (the glibc-upgrade index corruption risk).

## Parallel dump

`pg_dump -j N` requires the directory format; `pg_restore -j N` works with the
custom and directory formats (pg_dump and pg_restore reference pages, not
archived: these are long-standing, unchanged behaviours checked against
`--help` of the bundled binaries).

## Moving a data directory

No PostgreSQL tool exists for this. PostgreSQL stores no absolute path to the
data directory inside it except: `postmaster.opts` (rewritten at each start),
`postmaster.pid` (absent when stopped), tablespace symlinks in `pg_tblspc/`
(absolute), and any path a user wrote into `postgresql.auto.conf` (for example
`archive_command`). The package itself keys its lock file and its fallback
socket directory to the path, in the per-user runtime directory.
