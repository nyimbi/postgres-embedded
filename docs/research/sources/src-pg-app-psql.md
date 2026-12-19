# src-pg-app-psql

- title: PostgreSQL documentation: psql
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/app-psql.html
- fetched: 2026-12-19
- sha256: 835db7f1bd5c63cc1f93c6f1d6ae022f4a8c1ef990d3b8e30fce2ad2f26018b9
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting '#Prompts can contain terminal control ch' in the stored markdown"

> #Prompts can contain terminal control characters which, for example, change the color, background, or style of the prompt text, or change the title of the terminal window. In order for the line editing features of Readline to work properly, these non-printing control characters must be designated as invisible by surrounding them with `%[`

## Passage 2
- locator: "passage starting ') command line option can also be useful' in the stored markdown"

> ) command line option can also be useful to disable use of Readline for a single run of psql. This prevents tab completion, use or recording of command line history, and editing of multi-line commands. It is particularly useful when you need to copy-and-paste text that contains `TAB`

## Claim

psql offers line editing and command history in interactive use (the archived page documents them).

## Stop

Nothing about the build flags that enable them.
