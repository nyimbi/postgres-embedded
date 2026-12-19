# src-pg-dump
- title: PostgreSQL documentation: pg_dump
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/app-pgdump.html
- fetched: 2026-12-18
- sha256: e32c6017852df68d043b4336c1fc4bc5b21aa330495fcfcf12c81e78a6c05bd4
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'Requesting exclusive locks on database o' in the stored markdown"
- locator: "passage starting 'Requesting exclusive locks on database o' in the stored markdown"
- locator: "passage starting 'Requesting exclusive locks on database o' in the stored markdown"
- locator: "passage starting 'Requesting exclusive locks on database o' in the stored markdown"
- locator: "passage starting 'Requesting exclusive locks on database o' in the stored markdown"
- locator: "passage starting 'Requesting exclusive locks on database o' in the stored markdown"
- locator: "passage starting 'Requesting exclusive locks on database o' in the stored markdown"
- locator: "passage starting 'Requesting exclusive locks on database o' in the stored markdown"
- locator: "passage starting 'Requesting exclusive locks on database o' in the stored markdown"
- locator: "passage starting 'Requesting exclusive locks on database o' in the stored markdown"
- locator: "passage starting 'Requesting exclusive locks on database o' in the stored markdown"
- locator: "passage starting 'Requesting exclusive locks on database o' in the stored markdown"
- locator: "passage starting 'Requesting exclusive locks on database o' in the stored markdown"
- locator: "passage starting 'Requesting exclusive locks on database o' in the stored markdown"

## Passage 1
- locator: "passage starting 'Requesting exclusive locks on database o' in the stored markdown"

> Requesting exclusive locks on database objects while running a parallel dump could cause the dump to fail. The reason is that the pg_dump leader process requests shared locks (ACCESS SHARE) on the objects that the worker processes are going to dump later in order to make sure that nobody deletes them and makes them go away while the dump is running. If another client then requests an exclusive lock on a table, that lock will not be granted but will be queued waiting for the shared lock of the leader process to be released. Consequently any other access to the table will not be granted either and will queue after the exclusive lock request. This includes the worker process trying to dump the table. Without any precautions this would be a classic deadlock situation. To detect this conflict, the pg_dump worker process requests another shared lock using the `NOWAIT`

## Passage 2
- locator: "passage starting 'Run the dump in parallel by dumping * nj' in the stored markdown"

> Run the dump in parallel by dumping * njobs* tables simultaneously. This option may reduce the time needed to perform the dump but it also increases the load on the database server. You can only use this option with the directory output format because this is the only output format where multiple processes can write their data at the same time.

## Passage 3
- locator: "passage starting 'When creating an archive (non-text) outp' in the stored markdown"

> When creating an archive (non-text) output file, it is advisable not to restrict the set of database objects dumped, but instead plan to apply any desired object filtering when reading the archive with pg_restore. This will preserve flexibility and possibly avoid problems at restore time; for details see the pg_restore documentation. In particular, dumping table data without the corresponding table definition (via `--no-schema`

## Passage 4
- locator: "passage starting 'This option is relevant only when creati' in the stored markdown"

> This option is relevant only when creating a dump that includes data but does not include schema. It instructs pg_dump to include commands to temporarily disable triggers on the target tables while the data is restored. Use this if you have referential integrity checks or other triggers on the tables that you do not want to invoke during data restore.

## Passage 5
- locator: "passage starting 'is used, pg_dump emits commands to disab' in the stored markdown"

> is used, pg_dump emits commands to disable triggers on user tables before inserting the data, and then commands to re-enable them after the data has been inserted. If the restore is stopped in the middle, the system catalogs might be left in the wrong state.

## Passage 6
- locator: "passage starting 'option, so that restoring the subscripti' in the stored markdown"

> option, so that restoring the subscription does not make remote connections for creating a replication slot or for initial table copy. That way, the dump can be restored without requiring network access to the remote servers. It is then up to the user to reactivate the subscriptions in a suitable way. If the involved hosts have changed, the connection information might have to be changed. It might also be appropriate to truncate the target tables before initiating a new full table copy. If users intend to copy initial data during refresh they must create the slot with `two_phase = false`

## Passage 7
- locator: "passage starting 'Output a directory-format archive suitab' in the stored markdown"

> Output a directory-format archive suitable for input into pg_restore. This will create a directory with one file for each table and large object being dumped, plus a so-called Table of Contents file describing the dumped objects in a machine-readable format that pg_restore can read. A directory format archive can be manipulated with standard Unix tools; for example, files in an uncompressed archive can be compressed with the gzip, lz4, or zstd tools. This format is compressed by default using `gzip`

## Passage 8
- locator: "passage starting 'are specified, pg_dump makes no attempt ' in the stored markdown"

> are specified, pg_dump makes no attempt to dump any other database objects that the selected object(s) might depend upon. Therefore, there is no guarantee that the results of a dump so generated can be successfully restored by themselves into a clean database. For example, if a table whose definition includes a foreign key is specified to be restored, the table referenced by the foreign key is not automatically restored.

## Passage 9
- locator: "passage starting '-format archive suitable for input into ' in the stored markdown"

> -format archive suitable for input into pg_restore. The tar format is compatible with the directory format: extracting a tar-format archive produces a valid directory-format archive. However, the tar format does not support compression. Also, when using tar format the relative order of table data items cannot be changed during restore.

## Passage 10
- locator: "passage starting 'Restoring a dump causes the destination ' in the stored markdown"

> Restoring a dump causes the destination to execute arbitrary code of the source superusers' choice. Partial dumps and partial restores do not limit that. If the source superusers are not trusted, the dumped SQL statements must be inspected before restoring. Non-plain-text dumps can be inspected by using pg_restore's `--file`

## Passage 11
- locator: "passage starting 'The alternative archive file formats mus' in the stored markdown"

> The alternative archive file formats must be used with pg_restore to rebuild the database. They allow pg_restore to be selective about what is restored, or even to reorder the items prior to being restored. The archive file formats are designed to be portable across architectures.

## Claim

pg_dump can run jobs in parallel for the directory format and supports selective dumps.

## Stop

Nothing about restore-side options beyond what it names.
