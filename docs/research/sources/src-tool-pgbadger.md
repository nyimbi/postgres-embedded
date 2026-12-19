# src-tool-pgbadger
- title: pgBadger README
- publisher: the project's maintainers
- url: https://github.com/darold/pgbadger
- fetched: 2026-12-18
- sha256: 4f303f3019e805105738d3892b56ccc27570072882c09c1acede113c3e4f47fa
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'With the per-database option ( -E | --ex' in the stored markdown"
- locator: "passage starting 'With the per-database option ( -E | --ex' in the stored markdown"

## Passage 1
- locator: "passage starting 'With the per-database option ( -E | --ex' in the stored markdown"

> With the per-database option ( -E | --explode ), reports of each database are stored into a subdirectory of the output directory named after the database. Database names that are not safe as a path are percent-encoded: characters /, \, % and control characters, a leading dot, purely numeric names and names of files written by pgBadger in the output directory (LAST_PARSED for example). For example database "2025" is stored into directory "%32025" and database "../foo" into "%2E.%2Ffoo". Regular database names are not changed.

## Passage 2
- locator: "passage starting 'pgBadger includes an automatic increment' in the stored markdown"

> pgBadger includes an automatic incremental report mode using option -I or --incremental. When running in this mode, pgBadger will generate one report per day and a cumulative report per week. Output is first done in binary format into the mandatory output directory (see option -O or --outdir), then in HTML format for daily and weekly reports with a main index file.

## Passage 3
- locator: "passage starting 'pgBadger is a PostgreSQL log analyzer bu' in the stored markdown"

> pgBadger is a PostgreSQL log analyzer built for speed providing fully detailed reports based on your PostgreSQL log files. It's a small standalone Perl script that outperforms any other PostgreSQL log analyzer.

## Passage 4
- locator: "passage starting 'If you just want to report duration and ' in the stored markdown"

> If you just want to report duration and number of queries and don't want all details about queries, set log_min_duration_statement to -1 to disable it and enable log_duration in your postgresql.conf file. If you want to add the most common query report, you can either choose to set log_min_duration_statement to a higher value or to enable log_statement.

## Passage 5
- locator: "passage starting 'Using the binary format it is possible t' in the stored markdown"

> Using the binary format it is possible to create custom incremental and cumulative reports. For example, if you want to refresh a pgBadger report each hour from a daily PostgreSQL log file, you can proceed by running the following commands each hour:

## Claim

pgBadger parses PostgreSQL logs and builds a detailed activity report with graphs.

## Stop

Nothing about live monitoring.
