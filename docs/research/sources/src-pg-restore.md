# src-pg-restore
- title: PostgreSQL documentation: pg_restore
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/app-pgrestore.html
- fetched: 2026-12-18
- sha256: a7878d32c905520508306a0f3edf2d5ef9d0e1a41e2ec72ae9e21bb1ebbbdb25
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'This option is relevant only when restor' in the stored markdown"
- locator: "passage starting 'This option is relevant only when restor' in the stored markdown"
- locator: "passage starting 'This option is relevant only when restor' in the stored markdown"
- locator: "passage starting 'This option is relevant only when restor' in the stored markdown"
- locator: "passage starting 'This option is relevant only when restor' in the stored markdown"
- locator: "passage starting 'This option is relevant only when restor' in the stored markdown"
- locator: "passage starting 'This option is relevant only when restor' in the stored markdown"
- locator: "passage starting 'This option is relevant only when restor' in the stored markdown"
- locator: "passage starting 'This option is relevant only when restor' in the stored markdown"
- locator: "passage starting 'This option is relevant only when restor' in the stored markdown"
- locator: "passage starting 'This option is relevant only when restor' in the stored markdown"
- locator: "passage starting 'This option is relevant only when restor' in the stored markdown"
- locator: "passage starting 'This option is relevant only when restor' in the stored markdown"
- locator: "passage starting 'This option is relevant only when restor' in the stored markdown"
- locator: "passage starting 'This option is relevant only when restor' in the stored markdown"

## Passage 1
- locator: "passage starting 'This option is relevant only when restor' in the stored markdown"

> This option is relevant only when restoring the contents of a table which has row security. By default, pg_restore will set row_security to off, to ensure that all data is restored in to the table. If the user does not have sufficient privileges to bypass row security, then an error is thrown. This parameter instructs pg_restore to set row_security to on instead, allowing the user to attempt to restore the contents of the table with row security enabled. This might still fail if the user does not have the right to insert the rows from the dump into the table.

## Passage 2
- locator: "passage starting 'pg_restore can operate in two modes. If ' in the stored markdown"

> pg_restore can operate in two modes. If a database name is specified, pg_restore connects to that database and restores archive contents directly into the database. Otherwise, a script containing the SQL commands necessary to rebuild the database is created and written to a file or standard output. This script output is equivalent to the plain text output format of pg_dump. Some of the options controlling the output are therefore analogous to pg_dump options.

## Passage 3
- locator: "passage starting 'pg_restore is a utility for restoring a ' in the stored markdown"

> pg_restore is a utility for restoring a PostgreSQL database from an archive created by pg_dump in one of the non-plain-text formats. It will issue the commands necessary to reconstruct the database to the state it was in at the time it was saved. The archive files also allow pg_restore to be selective about what is restored, or even to reorder the items prior to being restored. The archive files are designed to be portable across architectures.

## Passage 4
- locator: "passage starting '; ; Archive created at Mon Sep 14 13:55:' in the stored markdown"

> ; ; Archive created at Mon Sep 14 13:55:39 2009 ; dbname: DBDEMOS ; TOC Entries: 81 ; Compression: 9 ; Dump Version: 1.10-0 ; Format: CUSTOM ; Integer: 4 bytes ; Offset: 8 bytes ; Dumped from database version: 8.3.5 ; Dumped by pg_dump version: 8.3.8 ; ; ; Selected TOC Entries: ; 3; 2615 2200 SCHEMA - public pasha 1861; 0 0 COMMENT - SCHEMA public pasha 1862; 0 0 ACL - public pasha 317; 1247 17715 TYPE public composite pasha 319; 1247 25899 DOMAIN public domain0 pasha

## Passage 5
- locator: "passage starting 'Run the most time-consuming steps of pg_' in the stored markdown"

> Run the most time-consuming steps of pg_restore — those that load data, create indexes, or create constraints — concurrently, using up to * njobs* concurrent sessions. This option can dramatically reduce the time to restore a large database to a server running on a multiprocessor machine. This option is ignored when emitting a script rather than connecting directly to a database server.

## Passage 6
- locator: "passage starting 'pg_restore — restore a PostgreSQL databa' in the stored markdown"

> pg_restore — restore a PostgreSQL database from an archive file created by pg_dump

## Passage 7
- locator: "passage starting 'database, be careful to load the output ' in the stored markdown"

> database, be careful to load the output of pg_restore into a truly empty database; otherwise you are likely to get errors due to duplicate definitions of the added objects. To make an empty database without any local additions, copy from `template0`

## Passage 8
- locator: "passage starting 'switch can be any database existing in t' in the stored markdown"

> switch can be any database existing in the cluster; pg_restore only uses it to issue the `CREATE DATABASE`

## Passage 9
- locator: "passage starting ') lacks privileges needed by pg_restore,' in the stored markdown"

> ) lacks privileges needed by pg_restore, but can switch to a role with the required rights. Some installations have a policy against logging in directly as a superuser, and use of this option allows restores to be performed without violating the policy.`PGHOST`

## Passage 10
- locator: "passage starting ", pg_restore also restores the database'" in the stored markdown"

> , pg_restore also restores the database's comment if any, and any configuration variable settings that are specific to this database, that is, any `ALTER DATABASE ... SET ...`

## Claim

pg_restore restores a custom or directory archive, with parallel jobs and selective restore via list filtering.

## Stop

Nothing about verification of the restored data.
