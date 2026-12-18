# src-vec-pgvector

- title: pgvector README
- publisher: pgvector project
- url: https://github.com/pgvector/pgvector
- fetched: 2026-12-18
- sha256: e83fdc5ade4b181bf6b9c78099fdac460eb73f858411c78fb87485c086a15784
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'HNSW' selected from the stored markdown (passage 1)"

> An HNSW index creates a multilayer graph. It has better query performance than IVFFlat (in terms of speed-recall tradeoff), but has slower build times and uses more memory. Also, an index can be created without any data in the table since there isn’t a training step like IVFFlat.

## Passage 2
- locator: "keyword 'HNSW' selected from the stored markdown (passage 2)"

> An IVFFlat index divides vectors into lists, and then searches a subset of those lists that are closest to the query vector. It has faster build times and uses less memory than HNSW, but has lower query performance (in terms of speed-recall tradeoff).

## Claim

pgvector supports exact and approximate nearest-neighbour search with IVFFlat and HNSW indexes and several vector types.

## Stop

Nothing about PostGIS or AGE.
