"""rum: full-text search index that returns ranked results from the index.

Use it when full-text search must order matches by position or proximity
(``<=>`` distance) without a sort step, for example phrase-like ranking of
short documents. It needs the rum extension, which is not part of contrib.
"""


def run(pg, database):
    pg.create_extension('rum', database=database)
    pg.psql("""
        create table docs (id int, body tsvector);
        insert into docs values
            (1, to_tsvector('english', 'postgres full text search with ranking')),
            (2, to_tsvector('english', 'ranking pages by distance from a query')),
            (3, to_tsvector('english', 'unrelated note about tea'));
        create index docs_rum on docs using rum (body rum_tsvector_ops);
    """, database=database)

    hits = pg.rows("""
        select id, body <=> to_tsquery('english', 'ranking & distance') as d
        from docs where body @@ to_tsquery('english', 'ranking & distance')
        order by d
    """, database=database)
    assert [row['id'] for row in hits] == [2]
    assert pg.rows("select id from docs where body @@ to_tsquery('english', 'tea')",
                   database=database) == [{'id': 3}]
