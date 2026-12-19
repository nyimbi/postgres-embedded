# src-psycopg-adapt

- title: psycopg 3 documentation: Adaptation
- publisher: psycopg project
- url: https://www.psycopg.org/psycopg3/docs/basic/adapt.html
- fetched: 2026-12-19
- sha256: ca4c87771b22c02eda61a169698d826224eba3e9020143652e7e30f18b752b92
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: keyword selection from the stored markdown

> Converting the following data types between Python and PostgreSQL works out-of-the-box and doesn’t require any configuration. If you need to customise the conversion you should take a look at Data adaptation configuration.

## Passage 2
- locator: keyword selection from the stored markdown

> Times with timezone are silly objects, because you cannot know the offset of a timezone with daylight saving time rules without knowing the date too.

## Claim

psycopg maps PostgreSQL types to Python objects, choosing the adapter per type.

## Stop

Nothing about embedded servers.
