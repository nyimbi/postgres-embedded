# Vector search with pgvector

Practical guidance for the pgvector in this wheel (0.8.6): which embedding
model to reach for, and the schema and index choices that matter more than
the model. Everything in "What pgvector supports" was checked against the
shipped extension, not quoted from documentation.

## What pgvector 0.8.6 supports

| | Limit / support |
|---|---|
| `vector(n)` in an HNSW index | **max 2000 dims** (`ERROR: column cannot have more than 2000 dimensions for hnsw index`) |
| `halfvec(n)` | 4000 dims (a 2048-dim HNSW index builds fine) |
| `bit(n)` | 64000 dims; `bit(768)` with `bit_hamming_ops` works |
| `sparsevec(n, k)` | sparse vectors, up to 1000 non-zero elements |
| HNSW opclasses | `vector_{l2,ip,cosine,l1}_ops`, `halfvec_*`, `sparsevec_*`, `bit_{hamming,jaccard}_ops` |
| 0.8 knobs | `hnsw.iterative_scan`, `hnsw.max_scan_tuples`, `hnsw.scan_mem_multiplier`, `hnsw.ef_search`, `ivfflat.iterative_scan`, `ivfflat.probes` |

That 2000-dim limit is the one that decides your model: anything larger needs
`halfvec`, or Matryoshka truncation.

## Choosing a small embedding model

| Use case | Model | Dims | Notes |
|---|---|---|---|
| Fastest general English | `all-MiniLM-L6-v2` | 384 | Tiny, CPU-fast, the baseline to beat |
| Best small English | `BAAI/bge-small-en-v1.5` | 384 | Wants its query instruction prefix |
| Modern all-rounder | `google/embeddinggemma-300m`, `Qwen/Qwen3-Embedding-0.6B` | 768 / 1024 | Matryoshka: truncate to 512/768 and stay under the limit |
| Multilingual | `BAAI/bge-m3` | 1024 | 8192 tokens; dense + sparse + ColBERT → pairs with `sparsevec` |
| Long documents | `nomic-embed-text-v1.5` | 768 | 8192 context, Matryoshka |
| Code | `jina-embeddings-v2-base-code` | 768 | Code-aware, 8192 context |
| Reranker | `cross-encoder/ms-marco-MiniLM-L-6-v2` | none | Not an embedder: retrieve 50, rerank to 5 |

**Start with `bge-small-en-v1.5` at 384 dims.** It indexes cheaply, fits every
opclass with room to spare, and moving up to a 768/1024 Matryoshka model later
is a truncation away.

MTEB rankings move every few months, and they measure average tasks rather
than yours. Benchmark candidates on your own queries with recall@k before
believing any leaderboard.

## Schema

```sql
create extension vector;

create table documents (
    id        bigint generated always as identity primary key,
    model     text not null,               -- 'bge-small-en-v1.5@1'
    content   text not null,
    embedding vector(384) not null
);

create index documents_embedding_idx
    on documents using hnsw (embedding vector_cosine_ops);
```

`model` is not bookkeeping: embeddings from different models are not
comparable, and a silent model swap produces plausible-looking garbage.

## Indexing

- **HNSW over IVFFlat** for a mostly-static corpus or when you need stable
  recall without a training step. IVFFlat is cheaper to build and better when
  the table changes constantly.
- **`vector_cosine_ops` unless you have a reason.** With inner product,
  normalize at write time so `<=>` and `<#>` agree.
- **Tune `ef_search` (default 40) before blaming the model.** Most "bad recall"
  reports are index settings.
- **Build after bulk load**, not during: `maintenance_work_mem` determines
  whether the index build spills.

## Filtered search is where HNSW quietly fails

```sql
set hnsw.iterative_scan = relaxed_order;
select * from documents
 where tenant_id = 7
 order by embedding <=> $1 limit 5;
```

Without iterative scan the graph walk can stop after visiting a few hundred
nodes, most of which the `WHERE` rejects, and return fewer rows than exist.
0.8.6 has the fix; it is off by default. `hnsw.max_scan_tuples` (default
20000) bounds the work.

## Binary quantization as a prefilter

```sql
alter table documents add column embedding_bin bit(384);
-- fill from the sign of each component
create index on documents using hnsw (embedding_bin bit_hamming_ops);
```

Query the `bit` index for ~200 candidates, then rerank with the full
`vector` column. Roughly 32× smaller index for a small recall cost.

## The mistakes that dominate quality

1. **Dropping the instruction prefix.** `e5` needs `query: ` / `passage: `,
   `bge` its query instruction, `nomic` `search_query:` / `search_document:`.
   Forgetting them costs more than switching models gains.
2. **Mismatched preprocessing.** Same model, different chunking, truncation or
   normalization between indexing and querying.
3. **Reranking too late.** Retrieve wide (50 to 200) with HNSW, rerank narrow
   (5 to 20) with a cross-encoder.
4. **Embedding at query time on the hot path.** Cache the query vector when
   the same query repeats.

## Running the model

Embedding runs in your application, not in this wheel: the server only stores
vectors. `sentence-transformers` (PyTorch) or `fastembed` (ONNX Runtime, no
PyTorch, ~50 MB) both work; `fastembed` is the pragmatic choice for a
long-running process on CPU.
