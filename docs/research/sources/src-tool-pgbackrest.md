# src-tool-pgbackrest

- title: pgBackRest README
- publisher: the project's maintainers
- url: https://github.com/pgbackrest/pgbackrest
- fetched: 2026-12-18
- sha256: 965736461996b8b98a92e5069f50e4f62cebdccf31dce014e41c90fbe7145beb
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: keyword 'backup' selected from the stored markdown

> The manifest contains checksums for every file in the backup so that during a restore it is possible to use these checksums to speed processing enormously. On a delta restore any files not present in the backup are first removed and then checksums are generated for the remaining files. Files that match the backup are left in place and the rest of the files are restored as usual. Parallel processing can lead to a dramatic reduction in restore times.

## Passage 2
- locator: keyword 'backup' selected from the stored markdown

> Backups in the repository may be stored in the same format as a standard PostgreSQL cluster (including tablespaces). If compression is disabled and hard links are enabled it is possible to snapshot a backup in the repository and bring up a PostgreSQL cluster directly on the snapshot. This is advantageous for terabyte-scale databases that are time consuming to restore in the traditional way.

## Claim

pgBackRest performs full, differential and incremental PostgreSQL backups with retention, archive management and restore verification.

## Stop

Nothing about embedded servers or Python wrapping.
