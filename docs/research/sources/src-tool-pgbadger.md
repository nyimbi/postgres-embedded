# src-tool-pgbadger

- title: pgBadger README
- publisher: the project's maintainers
- url: https://github.com/darold/pgbadger
- fetched: 2026-12-18
- sha256: 4f303f3019e805105738d3892b56ccc27570072882c09c1acede113c3e4f47fa
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: keyword 'report' selected from the stored markdown

> With the per-database option ( -E | --explode ), reports of each database are stored into a subdirectory of the output directory named after the database. Database names that are not safe as a path are percent-encoded: characters /, \, % and control characters, a leading dot, purely numeric names and names of files written by pgBadger in the output directory (LAST_PARSED for example). For example database "2025" is stored into directory "%32025" and database "../foo" into "%2E.%2Ffoo". Regular database names are not changed.

## Passage 2
- locator: keyword 'report' selected from the stored markdown

> pgBadger includes an automatic incremental report mode using option -I or --incremental. When running in this mode, pgBadger will generate one report per day and a cumulative report per week. Output is first done in binary format into the mandatory output directory (see option -O or --outdir), then in HTML format for daily and weekly reports with a main index file.

## Claim

pgBadger parses PostgreSQL logs and builds a detailed activity report with graphs.

## Stop

Nothing about live monitoring.
