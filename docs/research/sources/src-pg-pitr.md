# src-pg-pitr

- title: PostgreSQL documentation: Continuous Archiving and Point-in-Time Recovery
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/continuous-archiving.html
- fetched: 2026-12-18
- sha256: ba981703004d582303cc393679e844cb65957ad9950ee30c7a2e2512933334d8
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "§ 25.3.1 Archiving, first paragraph"

> In an abstract sense, a running PostgreSQL system produces an indefinitely long sequence of WAL records. The system physically divides this sequence into WAL *segment files*, which are normally 16MB apiece (although the segment size can be altered during initdb). The segment files are given numeric names that reflect their position in the abstract WAL sequence. When not using WAL archiving, the system normally creates just a few segment files and then “recycles” them by renaming no-longer-needed segment files to higher segment numbers. It's assumed that segment files whose contents precede the last checkpoint are no longer of interest and can be recycled.

## Passage 2
- locator: "§ 25.3.2 Continuous Archiving, point-in-time recovery paragraph"

> It is not necessary to replay the WAL entries all the way to the end. We could stop the replay at any point and have a consistent snapshot of the database as it was at that time. Thus, this technique supports *point-in-time recovery*: it is possible to restore the database to its state at any time since your base backup was taken.

## Passage 3
- locator: "§ 25.3.1, logical versus physical backups"

> pg_dump and pg_dumpall do not produce file-system-level backups and cannot be used as part of a continuous-archiving solution. Such dumps are *logical* and do not contain enough information to be used by WAL replay.

## Claim

PostgreSQL documents continuous archiving plus WAL replay as the mechanism behind point-in-time recovery, and treats physical base backups as a different class from logical pg_dump dumps.

## Stop

Nothing about packaging, wrappers, or how a library might expose this.
