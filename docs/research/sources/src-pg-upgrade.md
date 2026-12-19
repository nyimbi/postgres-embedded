# src-pg-upgrade
- title: PostgreSQL documentation: pg_upgrade
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/pgupgrade.html
- fetched: 2026-12-18
- sha256: e6a7be4cc0439d38e0f639f07248caedddbb5bc8b8d3de225d74dd69c9a2ede0
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting "pg_upgrade.exe --old-datadir 'C:/Program" in the stored markdown"
- locator: "passage starting "pg_upgrade.exe --old-datadir 'C:/Program" in the stored markdown"
- locator: "passage starting "pg_upgrade.exe --old-datadir 'C:/Program" in the stored markdown"
- locator: "passage starting "pg_upgrade.exe --old-datadir 'C:/Program" in the stored markdown"
- locator: "passage starting "pg_upgrade.exe --old-datadir 'C:/Program" in the stored markdown"

## Passage 1
- locator: "passage starting "pg_upgrade.exe --old-datadir 'C:/Program" in the stored markdown"

> pg_upgrade.exe --old-datadir "C:/Program Files/PostgreSQL/12/data" --new-datadir "C:/Program Files/PostgreSQL/19/data" --old-bindir "C:/Program Files/PostgreSQL/12/bin" --new-bindir "C:/Program Files/PostgreSQL/19/bin"

## Passage 2
- locator: "passage starting 'can be on different file systems.) Clone' in the stored markdown"

> can be on different file systems.) Clone mode provides the same speed and disk space advantages but does not cause the old cluster to be unusable once the new cluster is started. Clone mode also requires that the old and new data directories be in the same file system. This mode is only available on certain operating systems and file systems. Swap mode may be the fastest if there are many relations, but you will not be able to access your old cluster once the file transfer step begins. Swap mode also requires that the old and new cluster data directories be in the same file system.

## Passage 3
- locator: "passage starting 'Always run the pg_upgrade binary of the ' in the stored markdown"

> Always run the pg_upgrade binary of the new server, not the old one. pg_upgrade requires the specification of the old and new cluster's data and executable (`bin`

## Passage 4
- locator: "passage starting 'pg_upgrade (formerly called pg_migrator)' in the stored markdown"

> pg_upgrade (formerly called pg_migrator) allows data stored in PostgreSQL data files to be upgraded to a later PostgreSQL major version without the data dump/restore typically required for major version upgrades, e.g., from 12.14 to 13.10 or from 14.9 to 15.5. It is not required for minor version upgrades, e.g., from 12.7 to 12.8 or from 14.1 to 14.5.

## Passage 5
- locator: "passage starting 'If you have already migrated the cluster' in the stored markdown"

> If you have already migrated the cluster to a platform with different char signedness (for example, from an x86-based system to an ARM-based system), you should use this option to specify the signedness matching the original platform's default char signedness. Additionally, it's essential not to modify any data files between migrating data files and running `pg_upgrade`

## Passage 6
- locator: "passage starting 'What this does is to record the links cr' in the stored markdown"

> What this does is to record the links created by pg_upgrade's link mode that connect files in the old and new clusters on the primary server. It then finds matching files in the standby's old cluster and creates links for them in the standby's new cluster. Files that were not linked on the primary are copied from the primary to the standby. (They are usually small.) This provides rapid standby upgrades. Unfortunately, rsync needlessly copies files associated with temporary and unlogged tables because these files don't normally exist on standby servers.

## Passage 7
- locator: "passage starting 'to create a dirty copy of the old cluste' in the stored markdown"

> to create a dirty copy of the old cluster while the server is running, then shut down the old server and run `rsync --checksum`

## Passage 8
- locator: "passage starting 'will verify the two clusters are compati' in the stored markdown"

> will verify the two clusters are compatible and then do the upgrade. You can use `pg_upgrade --check`

## Claim

pg_upgrade migrates a cluster to a newer major version by running the new binaries against the old data directory, with --old-bindir naming the old server.

## Stop

Nothing about the Python wrapper or wheel layout.
