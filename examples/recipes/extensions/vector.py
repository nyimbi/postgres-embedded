"""vector: vector similarity search with HNSW indexes (pgvector).

Use it for embeddings in the same database as the rest of the data, such as
nearest-neighbour lookup for semantic search or recommendations. Filtering
and joins stay in plain SQL, and the HNSW index makes the ORDER BY distance
LIMIT k query approximate but fast.
"""


def run(pg, database):
    pg.create_extension('vector', database=database)
    pg.psql("""
        create table documents (id int primary key, body text, embedding vector(3));
        insert into documents values
            (1, 'refund policy',   '[0.9, 0.1, 0.0]'),
            (2, 'shipping times',  '[0.1, 0.9, 0.1]'),
            (3, 'returns window',  '[0.8, 0.2, 0.1]'),
            (4, 'gift cards',      '[0.0, 0.1, 0.9]');
        create index documents_embedding on documents
            using hnsw (embedding vector_cosine_ops);
    """, database=database)

    # Two nearest documents to a query vector pointing mostly along axis 1.
    rows = pg.rows("""
        select id, body from documents
        order by embedding <=> '[1.0, 0.1, 0.0]' limit 2
    """, database=database)
    assert [row['id'] for row in rows] == [1, 3]

    # Cosine distance is 0 for a vector pointing the same way, whatever its length.
    distance = pg.rows("select embedding <=> '[1.8, 0.2, 0.0]' as d from documents where id = 1",
                       database=database)[0]['d']
    assert abs(distance) < 1e-6
    return rows
