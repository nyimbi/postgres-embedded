# src-pg-citext

- title: PostgreSQL documentation: citext
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/citext.html
- fetched: 2026-12-18
- sha256: f8d24ca998aa68de8a4c74f2cecb04c0b87d2a94fb5b31119062ee9013fae399
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'CREATE TABLE users ( nick CITEXT PRIMARY' in the stored markdown"

> CREATE TABLE users ( nick CITEXT PRIMARY KEY, pass TEXT NOT NULL ); INSERT INTO users VALUES ( 'larry', sha256(random()::text::bytea) ); INSERT INTO users VALUES ( 'Tom', sha256(random()::text::bytea) ); INSERT INTO users VALUES ( 'Damian', sha256(random()::text::bytea) ); INSERT INTO users VALUES ( 'NEAL', sha256(random()::text::bytea) ); INSERT INTO users VALUES ( 'Bjørn', sha256(random()::text::bytea) ); SELECT * FROM users WHERE nick = 'Larry';

## Passage 2
- locator: "passage starting 'The approach of lower-casing strings for' in the stored markdown"

> The approach of lower-casing strings for comparison does not handle some Unicode special cases correctly, for example when one upper-case letter has two lower-case letter equivalents. Unicode distinguishes between *case mapping* and *case folding* for this reason. Use nondeterministic collations instead of `citext`

## Claim

citext is a case-insensitive text type, so equality and indexes ignore case without lower() wrappers.

## Stop

Nothing about accents (it is case-insensitive only).
