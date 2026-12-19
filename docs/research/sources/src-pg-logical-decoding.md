# src-pg-logical-decoding
- title: PostgreSQL documentation: Logical Decoding
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/logicaldecoding.html
- fetched: 2026-12-18
- sha256: 0a28781b9216e4291b38ec8fe346224ba33dc8ee53d6fc75accc0e39794528a0
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'Changes can be consumed either using the' in the stored markdown"
- locator: "passage starting 'Changes can be consumed either using the' in the stored markdown"
- locator: "passage starting 'Changes can be consumed either using the' in the stored markdown"

## Passage 1
- locator: "passage starting 'Changes can be consumed either using the' in the stored markdown"

> Changes can be consumed either using the streaming replication protocol (see Section 54.4 and Section 47.3), or by calling functions via SQL (see Section 47.4). It is also possible to write additional methods of consuming the output of a replication slot without modifying core code (see Section 47.8).

## Passage 2
- locator: "passage starting 'The format in which those changes are st' in the stored markdown"

> The format in which those changes are streamed is determined by the output plugin used. An example plugin is provided in the PostgreSQL distribution. Additional plugins can be written to extend the choice of available formats without modifying any core code. Every output plugin has access to each individual new row produced by `INSERT`

## Passage 3
- locator: "passage starting 'Changes are sent out in streams identifi' in the stored markdown"

> Changes are sent out in streams identified by logical replication slots.

## Passage 4
- locator: "passage starting 'PostgreSQL provides infrastructure to st' in the stored markdown"

> PostgreSQL provides infrastructure to stream the modifications performed via SQL to external consumers. This functionality can be used for a variety of purposes, including replication solutions and auditing.

## Claim

Logical decoding consumes the WAL through replication slots and outputs logical changes, with slots retaining WAL until consumed.

## Stop

Nothing about subscriber setup.
