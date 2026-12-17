# Archived sources

Local copies of material this project relies on. Every copy below is from the
PostgreSQL 18.6 source tarball (`pgbuild/postgresql-18.6.tar.gz`, PostgreSQL
License), the same release the wheel bundles. Paths are relative to that tree.

| file | original path | cited by | used for |
|---|---|---|---|
| `postgresql-18.6/pg_basebackup.sgml` | `doc/src/sgml/ref/pg_basebackup.sgml` | `docs/research/backups-locale-move/` | `--incremental=OLDMANIFEST` |
| `postgresql-18.6/pg_combinebackup.sgml` | `doc/src/sgml/ref/pg_combinebackup.sgml` | same | chain order, `--link`/`--clone`, checksum limitation |
| `postgresql-18.6/pg_verifybackup.sgml` | `doc/src/sgml/ref/pg_verifybackup.sgml` | same | manifest and WAL verification |
| `postgresql-18.6/initdb.sgml` | `doc/src/sgml/ref/initdb.sgml` | same | `--locale-provider`, `--builtin-locale` |
| `postgresql-18.6/backup-incremental-excerpt.sgml` | `doc/src/sgml/backup.sgml`, section `backup-incremental-backup` | same | WAL summaries must cover prior-backup start LSN to current start LSN |
| `postgresql-18.6/config-summarize-wal-excerpt.sgml` | `doc/src/sgml/config.sgml`, `guc-summarize-wal` and `guc-wal-summary-keep-time` | same | `summarize_wal` is reloadable; summaries kept 10 days by default |
| `postgresql-18.6/charset-locale-providers-excerpt.sgml` | `doc/src/sgml/charset.sgml`, lines 360 to 420 | same | builtin provider: `C.UTF-8` collates by code point, needs UTF-8 |
| `postgresql-18.6/pg_upgrade-copy-template0-locale-excerpt.c` | `src/bin/pg_upgrade/pg_upgrade.c`, lines 430 to 510 | same | pg_upgrade copies template0's locale into the new cluster |
| `postgresql-18.6/pg_upgrade-unicode-check-excerpt.c` | `src/bin/pg_upgrade/check.c`, lines 1920 to 1975 | same | pg_upgrade reports objects affected by a Unicode version change |
