# src-tool-pgbackrest
- title: pgBackRest README
- publisher: the project's maintainers
- url: https://github.com/pgbackrest/pgbackrest
- fetched: 2026-12-18
- sha256: 965736461996b8b98a92e5069f50e4f62cebdccf31dce014e41c90fbe7145beb
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'The manifest contains checksums for ever' in the stored markdown"
- locator: "passage starting 'The manifest contains checksums for ever' in the stored markdown"
- locator: "passage starting 'The manifest contains checksums for ever' in the stored markdown"
- locator: "passage starting 'The manifest contains checksums for ever' in the stored markdown"
- locator: "passage starting 'The manifest contains checksums for ever' in the stored markdown"
- locator: "passage starting 'The manifest contains checksums for ever' in the stored markdown"
- locator: "passage starting 'The manifest contains checksums for ever' in the stored markdown"
- locator: "passage starting 'The manifest contains checksums for ever' in the stored markdown"

## Passage 1
- locator: "passage starting 'The manifest contains checksums for ever' in the stored markdown"

> The manifest contains checksums for every file in the backup so that during a restore it is possible to use these checksums to speed processing enormously. On a delta restore any files not present in the backup are first removed and then checksums are generated for the remaining files. Files that match the backup are left in place and the rest of the files are restored as usual. Parallel processing can lead to a dramatic reduction in restore times.

## Passage 2
- locator: "passage starting 'Backups in the repository may be stored ' in the stored markdown"

> Backups in the repository may be stored in the same format as a standard PostgreSQL cluster (including tablespaces). If compression is disabled and hard links are enabled it is possible to snapshot a backup in the repository and bring up a PostgreSQL cluster directly on the snapshot. This is advantageous for terabyte-scale databases that are time consuming to restore in the traditional way.

## Passage 3
- locator: "passage starting 'Retention policies can be set for full a' in the stored markdown"

> Retention policies can be set for full and differential backups to create coverage for any time frame. The WAL archive can be maintained for all backups or strictly for the most recent backups. In the latter case WAL required to make older backups consistent will be maintained in the archive.

## Passage 4
- locator: "passage starting 'Full, differential, and incremental back' in the stored markdown"

> Full, differential, and incremental backups are supported. pgBackRest is not susceptible to the time resolution issues of rsync, making differential and incremental backups safe without the requirement to checksum each file. Block-level backups save space by only copying the parts of files that have changed.

## Passage 5
- locator: "passage starting 'If page checksums are enabled pgBackRest' in the stored markdown"

> If page checksums are enabled pgBackRest will validate the checksums for every file that is copied during a backup. All page checksums are validated during a full backup and checksums in files that have changed are validated during differential and incremental backups.

## Passage 6
- locator: "passage starting 'When the repository is stored on version' in the stored markdown"

> When the repository is stored on versioned object storage, pgBackRest can read the repository as it was at a point-in-time. If backups are deleted or corrupted by accident, malware, or ransomware, a target time can be used to recover data from before the damage occurred.

## Passage 7
- locator: "passage starting 'An interrupted backup can be resumed fro' in the stored markdown"

> An interrupted backup can be resumed from the point where it was stopped. Files that were already copied are compared with the checksums in the manifest to ensure integrity. Since this operation can take place entirely on the repository host, it reduces load on the PostgreSQL host and saves time since checksum calculation is faster than compressing and retransmitting data.

## Claim

pgBackRest performs full, differential and incremental PostgreSQL backups with retention, archive management and restore verification.

## Stop

Nothing about embedded servers or Python wrapping.
