# vector

<!-- --8<-- [start:body] -->
Vector similarity search with HNSW indexes (pgvector).

## What it is

`vector` adds a fixed-dimension vector type for embeddings, three distance
operators and HNSW and IVFFlat index methods. The recipe uses cosine distance
(`<=>`) and an HNSW index. The project is pgvector, which is a separate project
from PostgreSQL.

## When to use it

Use it for embeddings stored in the same database as the rest of your data,
such as nearest-neighbour lookup for semantic search or recommendations.
Filters and joins stay in ordinary SQL next to the distance ordering.

## What the recipe does

1. Loads the extension into the recipe's own database.
2. Creates `documents` with a `vector(3)` column and inserts four documents with
   three-dimensional embeddings. Then it builds an HNSW index on the embedding,
   using `vector_cosine_ops`.
3. Orders the documents by cosine distance to a query vector and keeps the two
   nearest. The answer is documents 1 and 3.
4. Checks that a vector with the same direction as document 1, but twice as
   long, is at distance zero.

Each check ends in an `assert`, so the recipe fails loudly if the ranking or the
distance changes.

## Things to know

- `vector(3)` fixes the dimension. Each embedding must have exactly three
  values.
- `<=>` is cosine distance. Length does not affect it, so a vector and a scaled
  copy of it are at distance zero.
- An HNSW index only helps queries that order by the operator the index was
  built for. Here that is `vector_cosine_ops` with `<=>`.
- HNSW search is approximate. It can miss some true nearest neighbours. The
  answer here is exact because, on four rows, the planner reads the whole table
  and does not use the index. The index matters with many more rows.
- The other operators are `<->` for Euclidean (L2) distance and `<#>` for
  negative inner product.

## Run it

```bash
pytest tests/test_extension_recipes.py -k vector
```

## Further reading

[pgvector on GitHub](https://github.com/pgvector/pgvector)
<!-- --8<-- [end:body] -->
