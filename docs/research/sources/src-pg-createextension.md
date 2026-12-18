# src-pg-createextension

- title: PostgreSQL documentation: CREATE EXTENSION
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/sql-createextension.html
- fetched: 2026-12-18
- sha256: 5a5e4778e3be4bfe6e39d2f699e0b1f0be9efd01035de91ebdb3413da22d50b1
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'CREATE EXTENSION' selected from the stored markdown (passage 1)"

> Loading an extension essentially amounts to running the extension's script file. The script will typically create new SQL objects such as functions, data types, operators and index support methods. `CREATE EXTENSION`

## Passage 2
- locator: "keyword 'CREATE EXTENSION' selected from the stored markdown (passage 2)"

> Installing an extension as superuser requires trusting that the extension's author wrote the extension installation script in a secure fashion. It is not terribly difficult for a malicious user to create trojan-horse objects that will compromise later execution of a carelessly-written extension script, allowing that user to acquire superuser privileges. However, trojan-horse objects are only hazardous if they are in the `search_path`

## Claim

CREATE EXTENSION loads an extension into a database, with CASCADE resolving dependencies and VERSION/UPDATE choosing the script.

## Stop

Nothing about packaging or pruning scripts.
