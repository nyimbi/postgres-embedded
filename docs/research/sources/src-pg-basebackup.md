# src-pg-basebackup

- title: PostgreSQL documentation: pg_basebackup
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/app-pgbasebackup.html
- fetched: 2026-12-18
- sha256: 4d6b0fd5fe91393646d05352fda87ff845317d5178b5afef591d0c68aec8302e
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'incremental' selected from the stored markdown (passage 1)"

> pg_basebackup can take a full or incremental base backup of the database. When used to take a full backup, it makes an exact copy of the database cluster's files. When used to take an incremental backup, some files that would have been part of a full backup may be replaced with incremental versions of the same files, containing only those blocks that have been modified since the reference backup. An incremental backup cannot be used directly; instead, pg_combinebackup must first be used to combine it with the previous backups upon which it depends. See Section 25.3.3 for more information about incremental backups, and Section 25.3.5 for steps to recover from a backup.

## Passage 2
- locator: "keyword 'incremental' selected from the stored markdown (passage 2)"

> Performs an incremental backup. The backup manifest for the reference backup must be provided, and will be uploaded to the server, which will respond by sending the requested incremental backup.

## Claim

pg_basebackup takes full and incremental base backups, in plain or tar format, with a manifest.

## Stop

Nothing about combining incremental chains (that is pg_combinebackup) or verification (pg_verifybackup).
