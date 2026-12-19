# src-pg-basebackup
- title: PostgreSQL documentation: pg_basebackup
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/app-pgbasebackup.html
- fetched: 2026-12-18
- sha256: 4d6b0fd5fe91393646d05352fda87ff845317d5178b5afef591d0c68aec8302e
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'pg_basebackup can take a full or increme' in the stored markdown"
- locator: "passage starting 'pg_basebackup can take a full or increme' in the stored markdown"

## Passage 1
- locator: "passage starting 'pg_basebackup can take a full or increme' in the stored markdown"

> pg_basebackup can take a full or incremental base backup of the database. When used to take a full backup, it makes an exact copy of the database cluster's files. When used to take an incremental backup, some files that would have been part of a full backup may be replaced with incremental versions of the same files, containing only those blocks that have been modified since the reference backup. An incremental backup cannot be used directly; instead, pg_combinebackup must first be used to combine it with the previous backups upon which it depends. See Section 25.3.3 for more information about incremental backups, and Section 25.3.5 for steps to recover from a backup.

## Passage 2
- locator: "passage starting 'Performs an incremental backup. The back' in the stored markdown"

> Performs an incremental backup. The backup manifest for the reference backup must be provided, and will be uploaded to the server, which will respond by sending the requested incremental backup.

## Passage 3
- locator: "passage starting 'Using a SHA hash function provides a cry' in the stored markdown"

> Using a SHA hash function provides a cryptographically secure digest of each file for users who wish to verify that the backup has not been tampered with, while the CRC-32C algorithm provides a checksum that is much faster to calculate; it is good at catching errors due to accidental changes but is not resistant to malicious modifications. Note that, to be useful against an adversary who has access to the backup, the backup manifest would need to be stored securely elsewhere or otherwise verified not to have been modified since the backup was taken.

## Passage 4
- locator: "passage starting 'Disables generation of a backup manifest' in the stored markdown"

> Disables generation of a backup manifest. If this option is not specified, the server will generate and send a backup manifest which can be verified using pg_verifybackup. The manifest is a list of every file present in the backup with the exception of any WAL files that may be included. It also stores the size, last modification time, and an optional checksum for each file.

## Passage 5
- locator: "passage starting 'In any mode, pg_basebackup makes sure th' in the stored markdown"

> In any mode, pg_basebackup makes sure the server is put into and out of backup mode automatically. Backups are always taken of the entire database cluster; it is not possible to back up individual databases or database objects. For selective backups, another tool such as pg_dump must be used.

## Claim

pg_basebackup takes full and incremental base backups, in plain or tar format, with a manifest.

## Stop

Nothing about combining incremental chains (that is pg_combinebackup) or verification (pg_verifybackup).
