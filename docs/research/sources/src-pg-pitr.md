# src-pg-pitr
- title: PostgreSQL documentation: Continuous Archiving and Point-in-Time Recovery
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/continuous-archiving.html
- fetched: 2026-12-18
- sha256: ba981703004d582303cc393679e844cb65957ad9950ee30c7a2e2512933334d8
- conversion: trafilatura 2.0 (markdown)
- locator: "§ 25.3.1 Archiving, first paragraph"
- locator: "§ 25.3.2 Continuous Archiving, point-in-time recovery paragraph"
- locator: "§ 25.3.1, logical versus physical backups"

## Passage 1
- locator: "selected from the stored markdown"

> In an abstract sense, a running PostgreSQL system produces an indefinitely long sequence of WAL records. The system physically divides this sequence into WAL *segment files*, which are normally 16MB apiece (although the segment size can be altered during initdb). The segment files are given numeric names that reflect their position in the abstract WAL sequence. When not using WAL archiving, the system normally creates just a few segment files and then “recycles” them by renaming no-longer-needed segment files to higher segment numbers. It's assumed that segment files whose contents precede the last checkpoint are no longer of interest and can be recycled.

## Passage 2
- locator: "selected from the stored markdown"

> It is not necessary to replay the WAL entries all the way to the end. We could stop the replay at any point and have a consistent snapshot of the database as it was at that time. Thus, this technique supports *point-in-time recovery*: it is possible to restore the database to its state at any time since your base backup was taken.

## Passage 3
- locator: "selected from the stored markdown"

> pg_dump and pg_dumpall do not produce file-system-level backups and cannot be used as part of a continuous-archiving solution. Such dumps are *logical* and do not contain enough information to be used by WAL replay.

## Passage 4
- locator: "method-supporting line selected from the stored markdown"

> The ability to restore the database to a previous point in time creates some complexities that are akin to science-fiction stories about time travel and parallel universes. For example, in the original history of the database, suppose you dropped a critical table at 5:15PM on Tuesday evening, but didn't realize your mistake until Wednesday noon. Unfazed, you get out your backup, restore to the point-in-time 5:14PM Tuesday evening, and are up and running. In *this* history of the database universe, you never dropped the table. But suppose you later realize this wasn't such a great idea, and would like to return to sometime Wednesday morning in the original history. You won't be able to if, while your database was up-and-running, it overwrote some of the WAL segment files that led up to the time you now wish you could get back to. Thus, to avoid this, you need to distinguish the series of WAL records generated after you've done a point-in-time recovery from those that were generated in the original database history.

## Passage 5
- locator: "method-supporting line selected from the stored markdown"

> Every time a new timeline is created, PostgreSQL creates a “timeline history” file that shows which timeline it branched off from and when. These history files are necessary to allow the system to pick the right WAL segment files when recovering from an archive that contains multiple timelines. Therefore, they are archived into the WAL archive area just like WAL segment files. The history files are just small text files, so it's cheap and appropriate to keep them around indefinitely (unlike the segment files which are large). You can, if you like, add comments to a history file to record your own notes about how and why this particular timeline was created. Such comments will be especially valuable when you have a thicket of different timelines as a result of experimentation.

## Passage 6
- locator: "method-supporting line selected from the stored markdown"

> . (The second part of the file name stands for an exact position within the WAL file, and can ordinarily be ignored.) Once you have safely archived the file system backup and the WAL segment files used during the backup (as specified in the backup history file), all archived WAL segments with names numerically less are no longer needed to recover the file system backup and can be deleted. However, you should consider keeping several backup sets to be absolutely certain that you can recover your data.

## Claim

PostgreSQL documents continuous archiving plus WAL replay as the mechanism behind point-in-time recovery, and treats physical base backups as a different class from logical pg_dump dumps.

## Stop

Nothing about packaging, wrappers, or how a library might expose this.
