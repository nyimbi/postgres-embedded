# src-psycopg-cursors

- title: psycopg 3 documentation: Cursors
- publisher: psycopg project
- url: https://www.psycopg.org/psycopg3/docs/advanced/cursors.html
- fetched: 2026-12-18
- sha256: 87d189807985310e05f44d2d4e3592fd9bc00201e5b89561362a437bf764d4c7
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'The previously described client-side cur' in the stored markdown"

> The previously described client-side cursors send the query and the parameters separately to the server. This is the most efficient way to process parametrised queries and allows building several features and optimizations. However, not all types of queries can be bound server-side; in particular no Data Definition Language query can. See Server-side binding for the description of these problems.

## Passage 2
- locator: "passage starting 'Using a server-side cursor it is possibl' in the stored markdown"

> Using a server-side cursor it is possible to process datasets larger than what would fit in the client’s memory. However for small queries they are less efficient because it takes more commands to receive their result, so you should use them only if you need to process huge results or if only a partial result is needed.

## Claim

psycopg 3 offers client-side cursors for efficient parametrized queries and server-side cursors for datasets larger than memory.

## Stop

Nothing about savepoints or locks.
