# Vector search, documents and graphs

The server side of a store, chunk, embed, search pipeline is built in. The
embedding model runs in your application; `bge-small-en-v1.5` (384 dimensions)
is a sound default.

```python
import postgres_embedded as ep

with ep.get_server("/srv/rag/pgdata") as pg:
    pg.create_vector_store("documents", dimensions=384)    # table, HNSW index, tsvector, GIN index
    pg.embed_and_store(embed, [{"text": t, "url": u} for t, u in pages])
    pg.semantic_search(query_vec, limit=5, where={"source": "docs"})
    pg.hybrid_search("turtle migration", query_vec, limit=5)   # reciprocal rank fusion
```

`embed` is any `Callable[[list[str]], list[list[float]]]`; its output is
checked against the table's dimension before anything is written. Also
available: `store_document`, `store_documents`, `seen_urls` (skip what is
already stored), `vector_store_info`, `reindex_vector`, `vacuum_vector` and
`schedule_maintenance` (pg_cron).

Two pgvector facts the helpers account for: HNSW indexes on `vector(n)` stop at
2000 dimensions (use `halfvec` or Matryoshka truncation beyond), and on 0.8 a
filtered HNSW query silently returns fewer rows than match unless
`hnsw.iterative_scan` is enabled, which `semantic_search(where=...)` does.
Model shortlist, schema, index tuning and binary-quantisation prefiltering:
[docs/vector-search.md](../vector-search.md).

Fetching and chunking are standard-library helpers that need no server:

```python
from postgres_embedded import fetch_page, fetch_sitemap, html_to_text, chunk_text

page = fetch_page(url, etag=previous_etag)        # conditional GET; page.not_modified on 304
urls = fetch_sitemap("https://example.com/sitemap.xml")
chunks = chunk_text(page.text, size=1200, overlap=200)
```

Apache AGE stores a property graph next to the vectors:

```python
pg.create_graph("social")
pg.cypher("social", "CREATE (:Person {name: 'ada'})-[:KNOWS]->(:Person {name: 'alan'})")
pg.cypher("social", "MATCH (p:Person) RETURN p.name", columns="(name agtype)")
pg.graph_labels("social")                          # {'Person': 2, 'KNOWS': 1, ...}
```

`cypher()` issues the `LOAD 'age'` and `search_path` that every new session
needs; raw SQL through `psql()` must do that itself.
