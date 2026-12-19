# src-pg-templatedbs

- title: PostgreSQL documentation: Template Databases
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/manage-ag-templatedbs.html
- fetched: 2026-12-18
- sha256: 89430ac143ac8d5864c3db0f60c31f2cd422c2d72be3a4f1d8ae41371f51a837
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting ', these objects will be copied into subs' in the stored markdown"

> , these objects will be copied into subsequently created user databases. This behavior allows site-local modifications to the standard set of objects in databases. For example, if you install the procedural language PL/Perl in `template1`

## Passage 2
- locator: "passage starting 'dump: the dump script should be restored' in the stored markdown"

> dump: the dump script should be restored in a pristine database to ensure that one recreates the correct contents of the dumped database, without conflicting with objects that might have been added to `template1`

## Passage 3
- locator: "passage starting ', you can create a “pristine” user datab' in the stored markdown"

> , you can create a “pristine” user database (one where no user-defined objects exist and where the system objects have not been altered) that contains none of the site-local additions in `template1`

## Claim

CREATE DATABASE ... TEMPLATE copies an existing database quickly, which is why test harnesses clone a template.

## Stop

Nothing about concurrency during cloning.
