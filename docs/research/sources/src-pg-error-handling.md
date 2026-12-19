# src-pg-error-handling
- title: PostgreSQL documentation: Error Handling
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/runtime-config-error-handling.html
- fetched: 2026-12-18
- sha256: 57659422eae750b80e440ec3c97cc1fa5e2df22a0bb1d6f9c65e179d9b5d9bbc
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting ': When set to `fsync`{.literal}, which i' in the stored markdown"
- locator: "passage starting ': When set to `fsync`{.literal}, which i' in the stored markdown"
- locator: "passage starting ': When set to `fsync`{.literal}, which i' in the stored markdown"

## Passage 1
- locator: "passage starting ': When set to `fsync`{.literal}, which i' in the stored markdown"

> : When set to `fsync`{.literal}, which is the default, [PostgreSQL]{.productname} will recursively open and synchronize all files in the data directory before crash recovery begins. The search for files will follow symbolic links for the WAL directory and each configured tablespace (but not any other symbolic links). This is intended to make sure that all WAL and data files are durably stored on disk before replaying changes. This applies whenever starting a database cluster that did not shut down cleanly, including copies created with [pg_basebackup]{.application}.

## Passage 2
- locator: "passage starting 'On some operating systems, the status of' in the stored markdown"

>   On some operating systems, the status of data in the kernel\'s page cache is unknown after a write-back failure. In some cases it might have been entirely forgotten, making it unsafe to retry; the second attempt may be reported as successful, when in fact the data has been lost. In these circumstances, the only way to avoid data loss is to recover from the WAL after any failure is reported, preferably after investigating the root cause of the failure and replacing any faulty hardware.

## Passage 3
- locator: "passage starting '`restart_after_crash`' in the stored markdown"

> `restart_after_crash`

## Passage 4
- locator: "passage starting '[`restart_after_crash`{.varname} (`boole' in the stored markdown"

> [`restart_after_crash`{.varname} (`boolean`{.type}) []{#id-1.6.6.17.2.2.1.3 .indexterm}]{.term} [\#](#GUC-RESTART-AFTER-CRASH){.id_link}

## Passage 5
- locator: "passage starting '[`exit_on_error`{.varname} (`boolean`{.t' in the stored markdown"

> [`exit_on_error`{.varname} (`boolean`{.type}) []{#id-1.6.6.17.2.1.1.3 .indexterm}]{.term} [\#](#GUC-EXIT-ON-ERROR){.id_link}

## Passage 6
- locator: "restart_after_crash description"

> : When set to on, which is the default, [PostgreSQL]{.productname} will automatically reinitialize after a backend crash. Leaving this value set to on is normally the best way to maximize the availability of the database. However, in some circumstances, such as when [PostgreSQL]{.productname} is being invoked by clusterware, it may be useful to disable the restart so that the clusterware can gain control and take any actions it deems appropriate.

## Claim

restart_after_crash makes the postmaster restart itself after a backend crash, and exit_on_error controls whether a session error terminates the session.

## Stop

Nothing about external supervisors.
