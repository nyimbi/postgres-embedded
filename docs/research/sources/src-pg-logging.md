# src-pg-logging
- title: PostgreSQL documentation: Logging Configuration
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/runtime-config-logging.html
- fetched: 2026-12-18
- sha256: 95e4b9b775cec8d4e2483e7d5adae94229ead36584da9d0eb20b026150e02499
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting ') #Allows sampling the duration of compl' in the stored markdown"
- locator: "passage starting ') #Allows sampling the duration of compl' in the stored markdown"
- locator: "passage starting ') #Allows sampling the duration of compl' in the stored markdown"
- locator: "passage starting ') #Allows sampling the duration of compl' in the stored markdown"
- locator: "passage starting ') #Allows sampling the duration of compl' in the stored markdown"
- locator: "passage starting ') #Allows sampling the duration of compl' in the stored markdown"
- locator: "passage starting ') #Allows sampling the duration of compl' in the stored markdown"
- locator: "passage starting ') #Allows sampling the duration of compl' in the stored markdown"
- locator: "passage starting ') #Allows sampling the duration of compl' in the stored markdown"
- locator: "passage starting ') #Allows sampling the duration of compl' in the stored markdown"
- locator: "passage starting ') #Allows sampling the duration of compl' in the stored markdown"
- locator: "passage starting ') #Allows sampling the duration of compl' in the stored markdown"
- locator: "passage starting ') #Allows sampling the duration of compl' in the stored markdown"
- locator: "passage starting ') #Allows sampling the duration of compl' in the stored markdown"
- locator: "passage starting ') #Allows sampling the duration of compl' in the stored markdown"
- locator: "passage starting ') #Allows sampling the duration of compl' in the stored markdown"

## Passage 1
- locator: "passage starting ') #Allows sampling the duration of compl' in the stored markdown"

> ) #Allows sampling the duration of completed statements that ran for at least the specified amount of time. This produces the same kind of log entries as log_min_duration_statement, but only for a subset of the executed statements, with sample rate controlled by log_statement_sample_rate. For example, if you set it to `100ms`

## Passage 2
- locator: "passage starting 'This setting only affects log messages p' in the stored markdown"

> This setting only affects log messages printed as a result of log_statement, log_min_duration_statement, and related settings. Non-zero values of this setting add some overhead, particularly if parameters are sent in binary form, since then conversion to text is required.

## Passage 3
- locator: "passage starting 'then all SQL statements that run 100ms o' in the stored markdown"

> then all SQL statements that run 100ms or longer will be considered for sampling. Enabling this parameter can be helpful when the traffic is too high to log all queries. If this value is specified without units, it is taken as milliseconds. Setting this to zero samples all statement durations. `-1`

## Passage 4
- locator: "passage starting 'then all SQL statements that run 250ms o' in the stored markdown"

> then all SQL statements that run 250ms or longer will be logged. Enabling this parameter can be helpful in tracking down unoptimized queries in your applications. If this value is specified without units, it is taken as milliseconds. Setting this to zero prints all statement durations. `-1`

## Passage 5
- locator: "passage starting ') #Sets the fraction of transactions who' in the stored markdown"

> ) #Sets the fraction of transactions whose statements are all logged, in addition to statements logged for other reasons. It applies to each new transaction regardless of its statements' durations. Sampling is stochastic, for example `0.1`

## Passage 6
- locator: "passage starting ') #Controls which SQL statements that ca' in the stored markdown"

> ) #Controls which SQL statements that cause an error condition are recorded in the server log. The current SQL statement is included in the log entry for any message of the specified severity or higher. Valid values are `DEBUG5`

## Passage 7
- locator: "passage starting 'list provides a convenient way to import' in the stored markdown"

> list provides a convenient way to import log files into a database table. This option emits log lines in comma-separated-values (CSV) format, with these columns: time stamp with milliseconds, user name, database name, process ID, client host:port number, session ID, per-session line number, command tag, session start time, virtual transaction ID, regular transaction ID, error severity, SQLSTATE code, error message, error message detail, hint, internal query that led to the error (if any), character count of the error position therein, error context, user query that led to the error (if any and enabled by `log_min_error_statement`

## Passage 8
- locator: "passage starting 'CREATE TABLE postgres_log ( log_time tim' in the stored markdown"

> CREATE TABLE postgres_log ( log_time timestamp(3) with time zone, user_name text, database_name text, process_id integer, connection_from text, session_id text, session_line_num bigint, command_tag text, session_start_time timestamp with time zone, virtual_transaction_id text, transaction_id bigint, error_severity text, sql_state_code text, message text, detail text, hint text, internal_query text, internal_query_pos integer, context text, query text, query_pos integer, location text, application_name text, backend_type text, leader_pid integer, query_id bigint, PRIMARY KEY (session_id, session_line_num) );

## Passage 9
- locator: "passage starting ') #When logging to syslog is enabled, th' in the stored markdown"

> ) #When logging to syslog is enabled, this parameter determines how messages are delivered to syslog. When on (the default), messages are split by lines, and long lines are split so that they will fit into 1024 bytes, which is a typical size limit for traditional syslog implementations. When off, PostgreSQL server log messages are delivered to the syslog service as is, and it is up to the syslog service to cope with the potentially bulky messages.

## Passage 10
- locator: "passage starting 'is enabled, this parameter will cause Po' in the stored markdown"

> is enabled, this parameter will cause PostgreSQL to truncate (overwrite), rather than append to, any existing log file of the same name. However, truncation will occur only when a new file is being opened due to time-based rotation, not during server startup or size-based rotation. When off, pre-existing files will be appended to in all cases. For example, using this setting in combination with a `log_filename`

## Passage 11
- locator: "passage starting ', etc., and automatically overwrite last' in the stored markdown"

> , etc., and automatically overwrite last week's log with this week's log, set `log_filename`

## Passage 12
- locator: "passage starting ', and `log_rotation_size`' in the stored markdown"

> , and `log_rotation_size`

## Passage 13
- locator: "passage starting ', log entries are output in “comma-separ' in the stored markdown"

> , log entries are output in “comma-separated value” (CSV) format, which is convenient for loading logs into programs. See Section 19.8.4 for details. logging_collector must be enabled to generate CSV-format log output.

## Passage 14
- locator: "passage starting '`log_parameter_max_length_on_error`' in the stored markdown"

> `log_parameter_max_length_on_error`

## Claim

log_min_duration_statement logs statements slower than a threshold, the basis of slow-query analysis.

## Stop

Nothing about log parsing tools.
