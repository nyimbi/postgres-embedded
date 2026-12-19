"""vector: vector similarity search with HNSW indexes (pgvector).

Nearest-neighbour lookup for embeddings, such as semantic search or
recommendations, with filters and joins kept in plain SQL. The walkthrough is
in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into this recipe's own database. It adds the
    # vector type and its distance operators.
    pg.create_extension('vector', database=database)

    # Step 2. vector(3) fixes every embedding to three dimensions. The text
    # literals are converted to vector on insert. The HNSW index uses
    # vector_cosine_ops, the operator class for cosine distance, so it serves
    # queries that order by <=>.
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

    # Step 3. <=> is cosine distance: 0 means the same direction and 2 means
    # opposite. ORDER BY that distance with LIMIT 2 returns the two nearest rows.
    # The query vector points mostly along the first axis, so documents 1 and 3
    # are nearest. On four rows the planner scans the table, so this answer is exact.
    rows = pg.rows("""
        select id, body from documents
        order by embedding <=> '[1.0, 0.1, 0.0]' limit 2
    """, database=database)
    assert [row['id'] for row in rows] == [1, 3]

    # Step 4. Cosine distance ignores length. [1.8, 0.2, 0.0] is document 1's
    # vector scaled by 2, so the distance is zero up to floating-point error. The
    # 1e-6 tolerance allows for that error.
    distance = pg.rows("select embedding <=> '[1.8, 0.2, 0.0]' as d from documents where id = 1",
                       database=database)[0]['d']
    assert abs(distance) < 1e-6
    return rows


if __name__ == '__main__':
    import platform

    _skip = (globals().get('SKIP_ON') or {}).get(platform.system())
    if _skip:
        print(f'skipped: {_skip}')
    else:
        with postgres_embedded.get_server(preload=globals().get('PRELOAD'),
                                          config=globals().get('CONFIG')) as pg:
            with pg.new_database(prefix='recipe') as database:
                run(pg, database)
                print('recipe ok')
