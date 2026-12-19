# src-pg-alterextension

- title: PostgreSQL documentation: ALTER EXTENSION
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/sql-alterextension.html
- fetched: 2026-12-18
- sha256: c9f168ed4487a39bf0d24c8b9c5f964eedd02cf69ef5add8ada0ab5eada0949f
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'The desired new version of the extension' in the stored markdown"

> The desired new version of the extension. This can be written as either an identifier or a string literal. If not specified, `ALTER EXTENSION UPDATE`

## Passage 2
- locator: "passage starting 'The name of an object to be added to or ' in the stored markdown"

> The name of an object to be added to or removed from the extension. Names of tables, aggregates, domains, foreign tables, functions, operators, operator classes, operator families, procedures, routines, sequences, text search objects, types, and views can be schema-qualified.

## Claim

ALTER EXTENSION ... UPDATE changes an installed extension to another version, and the target version must have an update path from the current one.

## Stop

Nothing about packaging or pruning scripts.
