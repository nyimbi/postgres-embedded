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
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"

## Passage 1
- locator: "passage starting 'In an abstract sense, a running PostgreS' in the stored markdown"

> In an abstract sense, a running PostgreSQL system produces an indefinitely long sequence of WAL records. The system physically divides this sequence into WAL *segment files*, which are normally 16MB apiece (although the segment size can be altered during initdb). The segment files are given numeric names that reflect their position in the abstract WAL sequence. When not using WAL archiving, the system normally creates just a few segment files and then “recycles” them by renaming no-longer-needed segment files to higher segment numbers. It's assumed that segment files whose contents precede the last checkpoint are no longer of interest and can be recycled.

## Passage 2
- locator: "passage starting 'It is not necessary to replay the WAL en' in the stored markdown"

> It is not necessary to replay the WAL entries all the way to the end. We could stop the replay at any point and have a consistent snapshot of the database as it was at that time. Thus, this technique supports *point-in-time recovery*: it is possible to restore the database to its state at any time since your base backup was taken.

## Passage 3
- locator: "passage starting 'pg_dump and pg_dumpall do not produce fi' in the stored markdown"

> pg_dump and pg_dumpall do not produce file-system-level backups and cannot be used as part of a continuous-archiving solution. Such dumps are *logical* and do not contain enough information to be used by WAL replay.

## Passage 4
- locator: "passage starting 'The ability to restore the database to a' in the stored markdown"

> The ability to restore the database to a previous point in time creates some complexities that are akin to science-fiction stories about time travel and parallel universes. For example, in the original history of the database, suppose you dropped a critical table at 5:15PM on Tuesday evening, but didn't realize your mistake until Wednesday noon. Unfazed, you get out your backup, restore to the point-in-time 5:14PM Tuesday evening, and are up and running. In *this* history of the database universe, you never dropped the table. But suppose you later realize this wasn't such a great idea, and would like to return to sometime Wednesday morning in the original history. You won't be able to if, while your database was up-and-running, it overwrote some of the WAL segment files that led up to the time you now wish you could get back to. Thus, to avoid this, you need to distinguish the series of WAL records generated after you've done a point-in-time recovery from those that were generated in the original database history.

## Passage 5
- locator: "passage starting 'Every time a new timeline is created, Po' in the stored markdown"

> Every time a new timeline is created, PostgreSQL creates a “timeline history” file that shows which timeline it branched off from and when. These history files are necessary to allow the system to pick the right WAL segment files when recovering from an archive that contains multiple timelines. Therefore, they are archived into the WAL archive area just like WAL segment files. The history files are just small text files, so it's cheap and appropriate to keep them around indefinitely (unlike the segment files which are large). You can, if you like, add comments to a history file to record your own notes about how and why this particular timeline was created. Such comments will be especially valuable when you have a thicket of different timelines as a result of experimentation.

## Passage 6
- locator: "passage starting '. (The second part of the file name stan' in the stored markdown"

> . (The second part of the file name stands for an exact position within the WAL file, and can ordinarily be ignored.) Once you have safely archived the file system backup and the WAL segment files used during the backup (as specified in the backup history file), all archived WAL segments with names numerically less are no longer needed to recover the file system backup and can be deleted. However, you should consider keeping several backup sets to be absolutely certain that you can recover your data.

## Passage 7
- locator: "passage starting 'If we continuously feed the series of WA' in the stored markdown"

> If we continuously feed the series of WAL files to another machine that has been loaded with the same base backup file, we have a *warm standby* system: at any point we can bring up the second machine and it will have a nearly-current copy of the database.

## Passage 8
- locator: "passage starting "subdirectory of the cluster's data direc" in the stored markdown"

> subdirectory of the cluster's data directory. The log records every change made to the database's data files. This log exists primarily for crash-safety purposes: if the system crashes, the database can be restored to consistency by “replaying” the log entries made since the last checkpoint. However, the existence of the log makes it possible to use a third strategy for backing up databases: we can combine a file-system-level backup with backup of the WAL files. If recovery is needed, we restore the file system backup and then replay from the backed-up WAL files to bring the system to a current state. This approach is more complex to administer than either of the previous approaches, but it has some significant benefits:

## Passage 9
- locator: "passage starting '. If the required summary files are not ' in the stored markdown"

> . If the required summary files are not present, an attempt to take an incremental backup will fail. The summaries present in this directory must cover all LSNs from the start LSN of the prior backup to the start LSN of the current backup. Since the server looks for WAL summaries just after establishing the start LSN of the current backup, the necessary summary files probably won't be instantly present on disk, but the server will wait for any missing files to show up. This also helps if the WAL summarization process has fallen behind. However, if the necessary files have already been removed, or if the WAL summarizer doesn't catch up quickly enough, the incremental backup will fail.

## Passage 10
- locator: "passage starting 'directory, so that replication slots tha' in the stored markdown"

> directory, so that replication slots that exist on the primary do not become part of the backup. Otherwise, the subsequent use of the backup to create a standby may result in indefinite retention of WAL files on the standby, and possibly bloat on the primary if hot standby feedback is enabled, because the clients that are using those replication slots will still be connecting to and updating the slots on the primary, not the standby. Even if the backup is only intended for use in creating a new primary, copying the replication slots isn't expected to be particularly useful, since the contents of those slots will likely be badly out of date by the time the new primary comes on line.

## Passage 11
- locator: "passage starting ', specify the shell command to use in th' in the stored markdown"

> , specify the shell command to use in the archive_command configuration parameter or specify the library to use in the archive_library configuration parameter. In practice these settings will always be placed in the `postgresql.conf`

## Passage 12
- locator: "passage starting 'or the target timeline ID in recovery_ta' in the stored markdown"

> or the target timeline ID in recovery_target_timeline. You cannot recover into timelines that branched off earlier than the base backup.

## Passage 13
- locator: "passage starting "archive_command = 'test ! -f '/mnt/serve" in the stored markdown"

> archive_command = 'test ! -f "/mnt/server/archivedir/%f" && cp "%p" "/mnt/server/archivedir/%f"' # Unix archive_command = 'copy "%p" "C:\\server\\archivedir\\%f"' # Windows

## Passage 14
- locator: "passage starting 'Archive commands and libraries should ge' in the stored markdown"

> Archive commands and libraries should generally be designed to refuse to overwrite any pre-existing archive file. This is an important safety feature to preserve the integrity of your archive in case of administrator error (such as sending the output of two different servers to the same archive directory). It is advisable to test your proposed archive library to ensure that it does not overwrite an existing file.

## Passage 15
- locator: "passage starting 'Since you have to keep around all the ar' in the stored markdown"

> Since you have to keep around all the archived WAL files back to your last base backup, the interval between base backups should usually be chosen based on how much storage you want to expend on archived WAL files. You should also consider how long you are prepared to spend recovering, if recovery should be necessary — the system will have to replay all those WAL segments, and that could take awhile if it has been a long time since the last base backup.

## Passage 16
- locator: "passage starting 'In rare cases, PostgreSQL may attempt to' in the stored markdown"

> In rare cases, PostgreSQL may attempt to re-archive a WAL file that was previously archived. For example, if the system crashes before the server makes a durable record of archival success, the server will attempt to archive the file again after restarting (provided archiving is still enabled). When an archive command or library encounters a pre-existing file, it should return a zero status or `true`

## Passage 17
- locator: "§ recovery target, first paragraph"

> If you want to recover to some previous point in time (say, right before the junior DBA dropped your main transaction table), just specify the required stopping point. You can specify the stop point, known as the “recovery target”, either by date/time, named restore point or by completion of a specific transaction ID. As of this writing only the date/time and named restore point options are very usable, since there are no tools to help you identify with any accuracy which transaction ID to use.

## Passage 18
- locator: "passage starting 'Normally, recovery will proceed through ' in the stored markdown"

> Normally, recovery will proceed through all available WAL segments, thereby restoring the database to the current point in time (or as close as possible given the available WAL segments). Therefore, a normal recovery will end with a “file not found” message, the exact text of the error message depending upon your choice of `restore_command`

## Claim

PostgreSQL documents continuous archiving plus WAL replay as the mechanism behind point-in-time recovery, and treats physical base backups as a different class from logical pg_dump dumps.

## Stop

Nothing about packaging, wrappers, or how a library might expose this.
