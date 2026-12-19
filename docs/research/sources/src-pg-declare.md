# src-pg-declare
- title: PostgreSQL documentation: DECLARE
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/sql-declare.html
- fetched: 2026-12-18
- sha256: 7bff7a6700512102a35c8430bba93c41006cb43e4ffa31f8e2f83e9b36eca27c
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'option specifies that the cursor should ' in the stored markdown"
- locator: "passage starting 'option specifies that the cursor should ' in the stored markdown"

## Passage 1
- locator: "passage starting 'option specifies that the cursor should ' in the stored markdown"

> option specifies that the cursor should return data in binary format. This reduces conversion effort for both the server and client, at the cost of more programmer effort to deal with platform-dependent binary data formats. As an example, if a query returns a value of one from an integer column, you would get a string of `1`

## Passage 2
- locator: "passage starting 'command, the Bind protocol message speci' in the stored markdown"

> command, the Bind protocol message specifies whether data is to be retrieved in text or binary format. This choice overrides the way that the cursor is defined. The concept of a binary cursor as such is thus obsolete when using extended query protocol — any cursor can be treated as either text or binary.

## Passage 3
- locator: "passage starting 'The server data structure underlying an ' in the stored markdown"

> The server data structure underlying an open cursor is called a *portal*. Portal names are exposed in the client protocol: a client can fetch rows directly from an open portal, if it knows the portal name. When creating a cursor with `DECLARE`

## Passage 4
- locator: "passage starting 'statement for cursors; a cursor is consi' in the stored markdown"

> statement for cursors; a cursor is considered to be open when it is declared. However, ECPG, the embedded SQL preprocessor for PostgreSQL, supports the standard SQL cursor conventions, including those involving `DECLARE`

## Passage 5
- locator: "passage starting 'Cursor sensitivity determines whether ch' in the stored markdown"

> Cursor sensitivity determines whether changes to the data underlying the cursor, done in the same transaction, after the cursor has been declared, are visible in the cursor. `INSENSITIVE`

## Claim

DECLARE defines a cursor so a large result can be fetched in bounded chunks.

## Stop

Nothing about driver-level server-side cursors.
