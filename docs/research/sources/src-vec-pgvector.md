# src-vec-pgvector
- title: pgvector README
- publisher: pgvector project
- url: https://github.com/pgvector/pgvector
- fetched: 2026-12-18
- sha256: e83fdc5ade4b181bf6b9c78099fdac460eb73f858411c78fb87485c086a15784
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"

## Passage 1
- locator: "passage starting 'An HNSW index creates a multilayer graph' in the stored markdown"

> An HNSW index creates a multilayer graph. It has better query performance than IVFFlat (in terms of speed-recall tradeoff), but has slower build times and uses more memory. Also, an index can be created without any data in the table since there isn’t a training step like IVFFlat.

## Passage 2
- locator: "passage starting 'An IVFFlat index divides vectors into li' in the stored markdown"

> An IVFFlat index divides vectors into lists, and then searches a subset of those lists that are closest to the query vector. It has faster build times and uses less memory than HNSW, but has lower query performance (in terms of speed-recall tradeoff).

## Passage 3
- locator: "passage starting 'A good place to start is creating an ind' in the stored markdown"

> A good place to start is creating an index on the filter column. This can provide fast, exact nearest neighbor search in many cases. Postgres has a number of index types for this: B-tree (default), hash, GiST, SP-GiST, GIN, and BRIN.

## Passage 4
- locator: "passage starting 'A higher value provides better recall at' in the stored markdown"

> A higher value provides better recall at the cost of speed, and it can be set to the number of lists for exact nearest neighbor search (at which point the planner won’t use the index)

## Passage 5
- locator: "passage starting 'You can add an index to use approximate ' in the stored markdown"

> You can add an index to use approximate nearest neighbor search, which trades some recall for speed. Unlike typical indexes, you will see different results for queries after adding an approximate index.

## Passage 6
- locator: "passage starting 'The phases for HNSW are:' in the stored markdown"

> The phases for HNSW are:

## Passage 7
- locator: "passage starting 'The phases for IVFFlat are:' in the stored markdown"

> The phases for IVFFlat are:

## Passage 8
- locator: "passage starting '`SELECT phase, round(100.0 * tuples_done' in the stored markdown"

> `SELECT phase, round(100.0 * tuples_done / nullif(tuples_total, 0), 1) AS "%" FROM pg_stat_progress_create_index;`

## Passage 9
- locator: "passage starting '`SELECT phase, round(100.0 * blocks_done' in the stored markdown"

> `SELECT phase, round(100.0 * blocks_done / nullif(blocks_total, 0), 1) AS "%" FROM pg_stat_progress_create_index;`

## Passage 10
- locator: "passage starting 'By default, pgvector performs exact near' in the stored markdown"

> By default, pgvector performs exact nearest neighbor search, which provides perfect recall.

## Passage 11
- locator: "passage starting 'You can use half-precision vectors or ha' in the stored markdown"

> You can use half-precision vectors or half-precision indexing to index up to 4,000 dimensions or binary quantization to index up to 64,000 dimensions. Other options are indexing subvectors (for models that support it) or dimensionality reduction.

## Passage 12
- locator: "passage starting 'For applications with multiple tenants, ' in the stored markdown"

> For applications with multiple tenants, sharing an approximate index between tenants means vectors from one tenant can affect recall (and speed) for other tenants.

## Passage 13
- locator: "passage starting 'To speed up queries with an IVFFlat inde' in the stored markdown"

> To speed up queries with an IVFFlat index, increase the number of inverted lists (at the expense of recall).

## Claim

pgvector supports exact and approximate nearest-neighbour search with IVFFlat and HNSW indexes and several vector types.

## Stop

Nothing about PostGIS or AGE.
