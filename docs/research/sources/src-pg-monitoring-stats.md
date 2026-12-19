# src-pg-monitoring-stats
- title: PostgreSQL documentation: Monitoring Database Activity
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/monitoring-stats.html
- fetched: 2026-12-18
- sha256: 41d38c4b0c9e9346c3c9aebbfcd695740b1923dba05c4a5b36366aeaff9f4b11
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"

## Passage 1
- locator: "passage starting '`WalInitSync`{.literal}                 ' in the stored markdown"

>   `WalInitSync`{.literal}                    Waiting for a newly initialized WAL file to reach durable storage.

## Passage 2
- locator: "passage starting 'Other ways of looking at the statistics ' in the stored markdown"

> Other ways of looking at the statistics can be set up by writing queries that use the same underlying statistics access functions used by the standard views shown above. For details such as the functions\' names, consult the definitions of the standard views. (For example, in [psql]{.application} you could issue `\d+ pg_stat_activity`{.literal}.) The access functions for per-database statistics take a database OID as an argument to identify which database to report on. The per-table and per-index functions take a table or index OID. The functions for per-function statistics take a function OID. Note that only tables, indexes, and functions in the current database can be seen with these functions.

## Passage 3
- locator: "passage starting 'The `pg_stat_io`{.structname} and `pg_st' in the stored markdown"

> The `pg_stat_io`{.structname} and `pg_statio_`{.structname} set of views are useful for determining the effectiveness of the buffer cache. They can be used to calculate a cache hit ratio. Note that while [PostgreSQL]{.productname}\'s I/O statistics capture most instances in which the kernel was invoked in order to perform I/O, they do not differentiate between data which had to be fetched from disk and that which already resided in the kernel page cache. Users are advised to use the [PostgreSQL]{.productname} statistics views in combination with operating system utilities for a more complete picture of their database\'s I/O performance.

## Passage 4
- locator: "passage starting 'Some of the information in the dynamic s' in the stored markdown"

> Some of the information in the dynamic statistics views shown in [Table 27.1](monitoring-stats.html#MONITORING-STATS-DYNAMIC-VIEWS-TABLE "Table 27.1. Dynamic Statistics Views"){.xref} is security restricted. Ordinary users can only see all the information about their own sessions (sessions belonging to a role that they are a member of). In rows about other sessions, many columns will be null. Note, however, that the existence of a session and its general properties such as its sessions user and database are visible to all users. Superusers and roles with privileges of built-in role [`pg_read_all_stats`{.literal}](predefined-roles.html#PREDEFINED-ROLE-PG-MONITOR){.link} can see all the information about all sessions.

## Passage 5
- locator: "passage starting 'Another important point is that when a s' in the stored markdown"

> Another important point is that when a server process is asked to display any of the accumulated statistics, accessed values are cached until the end of its current transaction in the default configuration. So the statistics will show static information as long as you continue the current transaction. Similarly, information about the current queries of all sessions is collected when any such information is first requested within a transaction, and the same information will be displayed throughout the transaction. This is a feature, not a bug, because it allows you to perform several queries on the statistics and correlate the results without worrying that the numbers are changing underneath you. When analyzing statistics interactively, or with expensive queries, the time delta between accesses to individual statistics can lead to significant skew in the cached statistics. To minimize skew, `stats_fetch_consistency`

## Passage 6
- locator: "passage starting 'shows the time taken to write, flush and' in the stored markdown"

> shows the time taken to write, flush and replay the most recent reported WAL location rather than zero as some users might expect. This is consistent with the goal of measuring synchronous commit and transaction visibility delays for recent write transactions. To reduce confusion for users expecting a different model of lag, the lag columns revert to NULL after a short time on a fully replayed idle system. Monitoring systems should choose whether to represent this as missing data, zero or continue to display the last known value.

## Passage 7
- locator: "passage starting '.) The access functions for per-database' in the stored markdown"

> .) The access functions for per-database statistics take a database OID as an argument to identify which database to report on. The per-table and per-index functions take a table or index OID. The functions for per-function statistics take a function OID. Note that only tables, indexes, and functions in the current database can be seen with these functions.

## Passage 8
- locator: "passage starting 'column approximates the delay before rec' in the stored markdown"

> column approximates the delay before recent transactions became visible to queries. If the standby server has entirely caught up with the sending server and there is no more WAL activity, the most recently measured lag times will continue to be displayed for a short time and then show NULL.

## Passage 9
- locator: "passage starting '| `xact_start`{.structfield} `timestamp ' in the stored markdown"

> | `xact_start`{.structfield} `timestamp with time zone`{.type}                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |

## Passage 10
- locator: "passage starting '| `backend_xmin`{.structfield} `xid`{.ty' in the stored markdown"

> | `backend_xmin`{.structfield} `xid`{.type}                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |

## Passage 11
- locator: "passage starting '`pg_stat_get_activity`{.function}, the u' in the stored markdown"

> `pg_stat_get_activity`{.function}, the underlying function of the `pg_stat_activity`{.structname} view, returns a set of records containing all the available information about each backend process. Sometimes it may be more convenient to obtain just a subset of this information. In such cases, another set of per-backend statistics access functions can be used; these are shown in [Table 27.40](monitoring-stats.html#MONITORING-STATS-BACKEND-FUNCS-TABLE "Table 27.40. Per-Backend Statistics Functions"){.xref}. These access functions use the session\'s backend ID number, which is a small integer (\>= 0) that is distinct from the backend ID of any concurrent session, although a session\'s ID can be recycled as soon as it exits. The backend ID is used, among other things, to identify the session\'s temporary schema if it has one. The function `pg_stat_get_backend_idset`{.function} provides a convenient way to list all the active backends\' ID numbers for invoking these functions. For example, to show the PIDs and current queries of all backends:

## Passage 12
- locator: "passage starting "| Identifier of this backend\\'s most rec" in the stored markdown"

> | Identifier of this backend\'s most recent query. If `state`{.structfield} is `active`{.literal} this field shows the identifier of the currently executing query. In all other states, it shows the identifier of last query that was executed. Query identifiers are not computed by default so this field will be null unless [compute_query_id](runtime-config-statistics.html#GUC-COMPUTE-QUERY-ID){.xref} parameter is enabled or a third-party module that computes query identifiers is configured.                                                                          |

## Passage 13
- locator: "passage starting "| Text of this backend\\'s most recent qu" in the stored markdown"

> | Text of this backend\'s most recent query. If `state`{.structfield} is `active`{.literal} this field shows the currently executing query. In all other states, it shows the last query that was executed. By default the query text is truncated at 1024 bytes; this value can be changed via the parameter [track_activity_query_size](runtime-config-statistics.html#GUC-TRACK-ACTIVITY-QUERY-SIZE){.xref}.                                                                                                                                                                       |

## Passage 14
- locator: "passage starting '| Returns a record of information about ' in the stored markdown"

> | Returns a record of information about the backend with the specified process ID, or one record for each active backend in the system if `NULL`{.literal} is specified. The fields returned are a subset of those in the `pg_stat_activity`{.structname} view.                                                                                                                                                                                                                                                                                                                                                                                                                    |

## Passage 15
- locator: "passage starting '`pg_stat_progress_create_index`{.structn' in the stored markdown"

>   `pg_stat_progress_create_index`{.structname}[]{#id-1.6.14.7.6.7.2.2.10.1.2 .indexterm}   One row for each backend running `CREATE INDEX`{.command} or `REINDEX`{.command}, showing current progress. See [Section 27.4.4](progress-reporting.html#CREATE-INDEX-PROGRESS-REPORTING "27.4.4. CREATE INDEX Progress Reporting"){.xref}.

## Passage 16
- locator: "passage starting '| []{#id-1.6.14.7.33.4.2.2.6.1.1.1 .inde' in the stored markdown"

> | []{#id-1.6.14.7.33.4.2.2.6.1.1.1 .indexterm} `pg_stat_get_xact_blocks_fetched`{.function} ( `oid`{.type} ) → `bigint`{.returnvalue}                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |

## Claim

PostgreSQL exposes live server activity (sessions, waits, I/O) through pg_stat_activity and related statistics views.

## Stop

Nothing about alerting, dashboards or metric export.
