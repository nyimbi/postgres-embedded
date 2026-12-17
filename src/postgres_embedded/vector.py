"""The database side of a store -> chunk -> embed -> search pipeline.

These are :class:`~postgres_embedded.PostgresServer` methods (the module is
imported by the package, which attaches them). The document table is shaped
so a third-party pgvector client can point at it: ``id``, ``vector``,
``metadata`` and ``created_at`` are the columns Semantica's ``PgVectorStore``
creates for itself, and it refuses to run unless ``vector`` already exists::

    with postgres_embedded.get_server() as pg:
        pg.create_vector_store('documents', dimensions=384)
        pg.store_document(text='hello world', url='https://example.com/')
        pg.semantic_search(embedding, limit=5)

No embedding model lives here -- :meth:`embed_and_store` takes any callable
from text to vectors.
"""

from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Union
import hashlib
import json
import re
import subprocess
import uuid

from .postgres_server import PostgresServer, _quote_ident

#: metric -> (operator, HNSW/IVFFlat opclass)
_METRICS = {
    'cosine': ('<=>', 'vector_cosine_ops'),
    'l2': ('<->', 'vector_l2_ops'),
    'inner_product': ('<#>', 'vector_ip_ops'),
}

_INDEX_TYPES = ('hnsw', 'ivfflat', 'none')

#: HNSW/IVFFlat index on vector(n) caps the dimension at 2000.
_MAX_INDEXED_DIMS = 2000

_EMBEDDING_RE = re.compile(r'^\[\s*-?[0-9.eE+]+(\s*,\s*-?[0-9.eE+]+)*\s*\]$')


def _vector_literal(embedding : Union[str, Sequence[float]]) -> str:
    """pgvector text form, ``[1,2,3]``, validated so it can be a psql variable."""
    if isinstance(embedding, str):
        if not _EMBEDDING_RE.match(embedding.strip()):
            raise ValueError(f'not a pgvector literal: {embedding[:40]!r}')
        return embedding.strip()
    values = [float(value) for value in embedding]
    if not values:
        raise ValueError('embedding is empty')
    return '[' + ','.join(repr(value) for value in values) + ']'


def _json_rows(output : str) -> List[Dict[str, Any]]:
    """Parse one JSON object per line, as the search queries return them.

    psql prints command tags (``SET``) even with ``-tA``, so only lines that
    look like objects are parsed.
    """
    return [json.loads(line) for line in output.splitlines() if line.startswith('{')]


def _where_clause(where : Optional[Mapping[str, Any]], variables : Dict[str, str],
                  column : str = 'metadata') -> str:
    """``and metadata->>'k' = :v`` for each entry, all parameterised.

    Values are compared as text (``metadata->>'k'`` is text): ``None`` becomes
    ``IS NULL``, a list or tuple becomes ``IN``. Keys and values never reach
    the SQL string.
    """
    if not where:
        return ''
    clauses = []
    for index, (key, value) in enumerate(where.items()):
        key_var, value_var = f'wk{index}', f'wv{index}'
        variables[key_var] = str(key)
        lookup = f"{column}->>:'{key_var}'"
        if value is None:
            clauses.append(f'{lookup} is null')
        elif isinstance(value, (list, tuple, set)):
            variables[value_var] = json.dumps([str(item) for item in value])
            clauses.append(f"{lookup} = any(select jsonb_array_elements_text(:'{value_var}'::jsonb))")
        else:
            variables[value_var] = str(value)
            clauses.append(f"{lookup} = :'{value_var}'")
    return ' where ' + ' and '.join(clauses)


def create_vector_store(self : PostgresServer, table : str = 'documents', *,
                        dimensions : int = 384, metric : str = 'cosine',
                        index : str = 'hnsw', hybrid : bool = True) -> str:
    """Create (or check) a document table with a vector column and indexes.

    Idempotent: an existing table is checked for a matching dimension and left
    alone. Requires the bundled pgvector.

    Args:
        table: table name.
        dimensions: vector size; must match the embedding model.
        metric: 'cosine', 'l2' or 'inner_product' -- chooses the index opclass.
        index: 'hnsw', 'ivfflat' or 'none'.
        hybrid: also add a generated ``tsv`` column and its GIN index, for
            :meth:`hybrid_search`.

    Returns:
        The table name.

    Raises:
        ValueError: for a bad dimension, metric or index type, or when the
            existing table has a different vector size.
    """
    if not isinstance(dimensions, int) or dimensions <= 0:
        raise ValueError(f'dimensions must be a positive int, got {dimensions!r}')
    if index in ('hnsw', 'ivfflat') and dimensions > _MAX_INDEXED_DIMS:
        raise ValueError(
            f'{dimensions} dimensions cannot be indexed by {index} on vector '
            f'(the limit is {_MAX_INDEXED_DIMS}); use halfvec or Matryoshka truncation')
    if metric not in _METRICS:
        raise ValueError(f'metric must be one of {sorted(_METRICS)}, got {metric!r}')
    if index not in _INDEX_TYPES:
        raise ValueError(f'index must be one of {_INDEX_TYPES}, got {index!r}')

    self.create_extension('pgvector')
    ident = _quote_ident(table)

    existing = self.psql(
        "select format_type(atttypid, atttypmod) from pg_attribute "
        "where attrelid = to_regclass(:'table') and attname = 'vector';",
        variables={'table': table}, tuples_only=True).strip()
    if existing:
        if existing != f'vector({dimensions})':
            raise ValueError(
                f'{table} already exists with vector column {existing}, '
                f'asked for vector({dimensions})')
        return table

    tsv = ("\n            tsv tsvector generated always as "
           "(to_tsvector('simple', content)) stored,") if hybrid else ''
    self.psql(f"""
        create table if not exists {ident} (
            id text primary key,
            vector vector({dimensions}),
            metadata jsonb not null default '{{}}'::jsonb,
            content text not null,
            content_hash text unique,{tsv}
            created_at timestamptz not null default now()
        );""", on_error_stop=True)

    if index != 'none':
        opclass = _METRICS[metric][1]
        self.psql(f"create index if not exists {_quote_ident(table + '_vector_idx')} "
                  f"on {ident} using {index} (vector {opclass});", on_error_stop=True)
    if hybrid:
        self.psql(f"create index if not exists {_quote_ident(table + '_tsv_idx')} "
                  f"on {ident} using gin (tsv);", on_error_stop=True)
    return table


def vector_store_info(self : PostgresServer, table : str = 'documents') -> Dict[str, Any]:
    """Shape and size of a document table: dimensions, rows, indexes, metric."""
    ident = _quote_ident(table)
    if self.psql("select to_regclass(:'t') is null;", variables={'t': table},
                 tuples_only=True).strip() == 't':
        raise ValueError(f'table {table!r} does not exist')
    dimensions = self.psql(
        "select format_type(atttypid, atttypmod) from pg_attribute "
        "where attrelid = :'t'::regclass and attname = 'vector';",
        variables={'t': table}, tuples_only=True).strip()
    rows = int(self.psql(f'select count(*) from {ident};', tuples_only=True).strip())
    columns = self.psql(
        "select string_agg(attname, ', ' order by attnum) from pg_attribute "
        "where attrelid = :'t'::regclass and attnum > 0 and not attisdropped;",
        variables={'t': table}, tuples_only=True).strip()
    indexes = {}
    for line in self.psql(
            "select indexname || '|' || pg_size_pretty(pg_relation_size(indexname::regclass)) "
            "|| '|' || coalesce(indexdef, '') from pg_indexes where tablename = :'t' order by 1;",
            variables={'t': table}, tuples_only=True).splitlines():
        name, size, definition = line.split('|', 2)
        indexes[name] = {'size': size, 'definition': definition}
    metric = next((name for name, (_op, opclass) in _METRICS.items()
                   if any(opclass in entry['definition'] for entry in indexes.values())), None)
    return {
        'table': table,
        'dimensions': dimensions,
        'rows': rows,
        'columns': columns,
        'hybrid': 'tsv' in columns,
        'metric': metric,
        'indexes': indexes,
        'size': self.psql(f"select pg_size_pretty(pg_total_relation_size('{ident}'::regclass));",
                         tuples_only=True).strip(),
    }


def _search_statements(where, ef_search, variables, table):
    """Session settings that make filtered HNSW behave, plus the table name."""
    statements = []
    if where or ef_search is not None:
        # hnsw.* settings exist only once the extension's library is loaded
        # into this backend; touching the type first defines them.
        statements.append('select null::vector;')
    if where:
        # Without this the graph walk can stop early and return fewer rows
        # than match once a WHERE clause is involved.
        statements.append('set hnsw.iterative_scan = relaxed_order;')
    if ef_search is not None:
        if not isinstance(ef_search, int) or ef_search <= 0:
            raise ValueError(f'ef_search must be a positive int, got {ef_search!r}')
        statements.append(f'set hnsw.ef_search = {ef_search};')
    return statements


def semantic_search(self : PostgresServer, embedding : Union[str, Sequence[float]], *,
                    table : str = 'documents', limit : int = 10,
                    where : Optional[Mapping[str, Any]] = None,
                    ef_search : Optional[int] = None) -> List[Dict[str, Any]]:
    """k-nearest documents by vector distance.

    Args:
        embedding: the query vector (list of floats, or a pgvector literal).
        table: a table from :meth:`create_vector_store`.
        limit: how many rows.
        where: metadata filters, ``{'source': 'docs'}`` ->
            ``metadata->>'source' = 'docs'``.
        ef_search: HNSW search width; raise it for better recall.

    Returns:
        Rows as dicts: ``id``, ``metadata``, ``content``, ``distance``.
    """
    if not isinstance(limit, int) or limit <= 0:
        raise ValueError(f'limit must be a positive int, got {limit!r}')
    ident = _quote_ident(table)
    metric = vector_store_info(self, table)['metric'] or 'cosine'
    operator = _METRICS[metric][0]
    variables = {'embedding': _vector_literal(embedding)}
    where_sql = _where_clause(where, variables)
    statements = _search_statements(where, ef_search, variables, table)
    statements.append(f"""
        select json_build_object(
            'id', id, 'metadata', metadata, 'content', content,
            'distance', vector {operator} :'embedding'::vector)::text
        from {ident}{where_sql}
        order by vector {operator} :'embedding'::vector
        limit {limit};""")
    return _json_rows(self.psql('\n'.join(statements), variables=variables,
                               tuples_only=True, on_error_stop=True))


def hybrid_search(self : PostgresServer, query_text : str,
                  embedding : Union[str, Sequence[float]], *,
                  table : str = 'documents', limit : int = 10, rrf_k : int = 60,
                  candidates : int = 50,
                  where : Optional[Mapping[str, Any]] = None) -> List[Dict[str, Any]]:
    """Full-text and vector results fused with reciprocal rank fusion.

    Needs ``hybrid=True`` on :meth:`create_vector_store` (the generated ``tsv``
    column).

    Args:
        query_text: the user's words, for the full-text arm.
        embedding: the query vector, for the semantic arm.
        table: the document table.
        limit: how many fused rows.
        rrf_k: the RRF constant; 60 is the usual choice.
        candidates: rows each arm contributes before fusion.
        where: metadata filters, applied to both arms.

    Returns:
        Rows as dicts: ``id``, ``metadata``, ``content``, ``score``.
    """
    if not isinstance(rrf_k, int) or rrf_k <= 0:
        raise ValueError(f'rrf_k must be a positive int, got {rrf_k!r}')
    if not isinstance(candidates, int) or candidates <= 0:
        raise ValueError(f'candidates must be a positive int, got {candidates!r}')
    info = vector_store_info(self, table)
    if not info['hybrid']:
        raise ValueError(
            f'{table} has no tsv column; create it with '
            'create_vector_store(..., hybrid=True) (or add a generated tsvector column)')
    ident = _quote_ident(table)
    metric = info['metric'] or 'cosine'
    operator = _METRICS[metric][0]
    variables = {'embedding': _vector_literal(embedding), 'query': query_text,
                 'k': str(rrf_k)}
    where_sql = _where_clause(where, variables)
    and_where = where_sql.replace(' where ', ' and ', 1) if where_sql else ''
    statements = _search_statements(where, None, variables, table)
    statements.append(f"""
        with vec as (
            select id, row_number() over (order by vector {operator} :'embedding'::vector) as rn
            from {ident}{where_sql}
            order by vector {operator} :'embedding'::vector
            limit {candidates}
        ), txt as (
            select id, row_number() over (
                       order by ts_rank_cd(tsv, websearch_to_tsquery('simple', :'query')) desc) as rn
            from {ident}
            where tsv @@ websearch_to_tsquery('simple', :'query'){and_where}
            limit {candidates}
        ), fused as (
            select id, sum(1.0 / (:'k'::int + rn)) as score
            from (select id, rn from vec union all select id, rn from txt) ranked
            group by id
        )
        select json_build_object(
            'id', d.id, 'metadata', d.metadata, 'content', d.content,
            'score', f.score)::text
        from fused f join {ident} d using (id)
        order by f.score desc
        limit {limit};""")
    return _json_rows(self.psql('\n'.join(statements), variables=variables,
                               tuples_only=True, on_error_stop=True))


def search(self : PostgresServer, query : str,
           embedder : Callable[[List[str]], List[Sequence[float]]], *,
           table : str = 'documents', limit : int = 10, mode : str = 'hybrid',
           where : Optional[Mapping[str, Any]] = None) -> List[Dict[str, Any]]:
    """Embed one query and search: :meth:`hybrid_search` or :meth:`semantic_search`.

    Args:
        query: the user's words.
        embedder: ``Callable[[list[str]], list[list[float]]]`` -- the same one
            used to index, or the vectors are incomparable.
        table, limit, where: see the two search methods.
        mode: 'hybrid' (needs the tsv column) or 'semantic'.
    """
    vectors = embedder([query])
    if len(vectors) != 1:
        raise ValueError(f'embedder returned {len(vectors)} vectors for one query')
    embedding = vectors[0]
    if mode == 'hybrid':
        return hybrid_search(self, query, embedding, table=table, limit=limit, where=where)
    if mode == 'semantic':
        return semantic_search(self, embedding, table=table, limit=limit, where=where)
    raise ValueError(f"mode must be 'hybrid' or 'semantic', got {mode!r}")


def _document_metadata(url, title, metadata) -> Dict[str, Any]:
    merged = dict(metadata or {})
    if url is not None:
        merged['url'] = url
    if title is not None:
        merged['title'] = title
    return merged


def store_document(self : PostgresServer, *, text : str, url : Optional[str] = None,
                   title : Optional[str] = None,
                   metadata : Optional[Mapping[str, Any]] = None,
                   embedding : Optional[Union[str, Sequence[float]]] = None,
                   table : str = 'documents') -> str:
    """Insert a document, or merge it into the one with the same content.

    ``content_hash`` is the conflict key, so re-storing an unchanged page is a
    metadata merge instead of a duplicate row.

    Args:
        text: the document body.
        url, title: stamped into ``metadata``.
        metadata: extra JSONB metadata, merged over the stored one.
        embedding: the vector, if you have it already (see :meth:`embed_and_store`).
        table: the document table.

    Returns:
        The row's id -- the existing row's when the content was already stored.
    """
    if not isinstance(text, str):
        raise TypeError(f'text must be a str, got {type(text).__name__}')
    ident = _quote_ident(table)
    variables = {
        'id': str(uuid.uuid4()),
        'content': text,
        'hash': hashlib.sha256(text.encode('utf-8')).hexdigest(),
        'metadata': json.dumps(_document_metadata(url, title, metadata)),
    }
    vector_sql, update_vector = 'null', f'{ident}.vector'
    if embedding is not None:
        variables['vector'] = _vector_literal(embedding)
        vector_sql = ":'vector'::vector"
        update_vector = f'coalesce(excluded.vector, {ident}.vector)'
    out = self.psql(f"""
        insert into {ident} (id, vector, metadata, content, content_hash)
        values (:'id', {vector_sql}, :'metadata'::jsonb, :'content', :'hash')
        on conflict (content_hash) do update
            set metadata = {ident}.metadata || excluded.metadata,
                vector = {update_vector}
        returning id;""", variables=variables, tuples_only=True, on_error_stop=True)
    return out.strip()


def store_documents(self : PostgresServer, rows : Iterable[Mapping[str, Any]], *,
                    table : str = 'documents', batch : int = 500) -> int:
    """Store many documents in batched round trips. Returns the number written.

    Each row accepts the keyword arguments of :meth:`store_document`, with
    ``text`` (or ``content``) required.
    """
    ident = _quote_ident(table)
    written = 0
    pending : List[Dict[str, Any]] = []

    def flush() -> int:
        # One row per content_hash: ON CONFLICT DO UPDATE cannot touch the
        # same row twice in a single statement.
        unique = {row['content_hash']: row for row in pending}
        out = self.psql(f"""
            with inserted as (
                insert into {ident} (id, vector, metadata, content, content_hash)
                select id, vector::vector, metadata, content, content_hash
                from jsonb_to_recordset(:'rows'::jsonb) as x(
                    id text, vector text, metadata jsonb, content text, content_hash text)
                on conflict (content_hash) do update
                    set metadata = {ident}.metadata || excluded.metadata,
                        vector = coalesce(excluded.vector, {ident}.vector)
                returning 1
            )
            select count(*) from inserted;""",
            variables={'rows': json.dumps(list(unique.values()))},
            tuples_only=True, on_error_stop=True)
        return int(out.strip())

    for row in rows:
        text = row.get('text', row.get('content'))
        if text is None:
            raise ValueError(f'row has neither text nor content: {dict(row)!r}')
        metadata = _document_metadata(row.get('url'), row.get('title'), row.get('metadata'))
        embedding = row.get('embedding')
        pending.append({
            'id': str(uuid.uuid4()),
            'content': text,
            'content_hash': hashlib.sha256(text.encode('utf-8')).hexdigest(),
            'metadata': metadata,
            'vector': None if embedding is None else _vector_literal(embedding),
        })
        if len(pending) >= batch:
            written += flush()
            pending = []
    if pending:
        written += flush()
    return written


def seen_urls(self : PostgresServer, urls : Iterable[str], *,
              table : str = 'documents') -> set:
    """Which of these URLs are already stored -- the crawl-loop dedupe."""
    wanted = list(urls)
    if not wanted:
        return set()
    ident = _quote_ident(table)
    out = self.psql(
        f"select distinct metadata->>'url' from {ident} "
        "where metadata->>'url' in (select jsonb_array_elements_text(:'urls'::jsonb));",
        variables={'urls': json.dumps(wanted)}, tuples_only=True)
    return {line for line in out.splitlines() if line}


def embed_and_store(self : PostgresServer,
                    embedder : Callable[[List[str]], List[Sequence[float]]],
                    rows : Iterable[Mapping[str, Any]], *,
                    table : str = 'documents', column : str = 'content',
                    batch : int = 32) -> int:
    """Embed rows with any model and store them.

    Args:
        embedder: ``Callable[[list[str]], list[list[float]]]`` -- fastembed,
            sentence-transformers, an API client. One model, consistently.
        rows: dicts with ``column`` (default ``content``) plus the
            :meth:`store_document` keys.
        table: the document table.
        column: which key holds the text to embed.
        batch: texts per embedder call.

    Returns:
        The number of documents written.

    Raises:
        ValueError: when the embedder returns the wrong number of vectors or a
            vector whose size does not match the table's column.
    """
    expected = vector_store_info(self, table)['dimensions']
    written = 0
    chunk : List[Dict[str, Any]] = []

    def flush() -> int:
        if not chunk:
            return 0
        texts = [row[column] for row in chunk]
        vectors = embedder(texts)
        if len(vectors) != len(texts):
            raise ValueError(f'embedder returned {len(vectors)} vectors for {len(texts)} texts')
        for row, vector in zip(chunk, vectors):
            got = f'vector({len(vector)})'
            if expected and got != expected:
                raise ValueError(f'embedding has {len(vector)} dims, {table} wants {expected}')
            row['embedding'] = vector
        return store_documents(self, chunk, table=table, batch=max(1, len(chunk)))

    for row in rows:
        if column not in row:
            raise ValueError(f'row has no {column!r} key: {sorted(row)!r}')
        chunk.append(dict(row))
        if len(chunk) >= batch:
            written += flush()
            chunk = []
    written += flush()
    return written


def reindex_vector(self : PostgresServer, table : str = 'documents',
                   *, index : Optional[str] = None) -> str:
    """Rebuild the vector index and refresh statistics after a bulk load.

    Returns the index that was rebuilt. ``VACUUM`` is included because a
    freshly loaded table has no visibility map worth using.
    """
    info = vector_store_info(self, table)
    if index is None:
        index = next((name for name, entry in info['indexes'].items()
                      if any(opclass in entry['definition']
                             for _op, opclass in _METRICS.values())), None)
        if index is None:
            raise ValueError(f'{table} has no vector index')
    self.psql(f'reindex index {_quote_ident(index)};', on_error_stop=True)
    self.psql(f'vacuum (analyze) {_quote_ident(table)};', on_error_stop=True)
    return index


def vacuum_vector(self : PostgresServer, table : str = 'documents') -> None:
    """VACUUM ANALYZE a document table (needs its own connection, as VACUUM does)."""
    self.psql(f'vacuum (analyze) {_quote_ident(table)};', on_error_stop=True)


def schedule_maintenance(self : PostgresServer, table : str = 'documents', *,
                         cron : str = '0 4 * * *',
                         name : Optional[str] = None) -> int:
    """Run ``ANALYZE`` on a document table on a cron schedule (needs pg_cron).

    ``VACUUM`` and ``REINDEX`` cannot be scheduled: pg_cron runs each command
    inside a transaction block, and PostgreSQL refuses both there. This
    schedules the one maintenance step that is allowed; run
    :meth:`reindex_vector` by hand after bulk loads.

    Returns the job id.
    """
    ident = _quote_ident(table)
    return self.schedule(name or f'maintain_{table}', cron, f'analyze {ident};')


for _function in (create_vector_store, vector_store_info, semantic_search,
                  hybrid_search, search, store_document, store_documents,
                  seen_urls, embed_and_store, reindex_vector, vacuum_vector,
                  schedule_maintenance):
    setattr(PostgresServer, _function.__name__, _function)
