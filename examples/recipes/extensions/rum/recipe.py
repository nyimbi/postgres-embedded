"""rum: full-text search index that returns ranked results from the index.

Use it when matches should come back ordered by how close the query words sit to
each other. rum is a third-party extension, not part of contrib. The walkthrough
is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the rum extension into the recipe's database.
    pg.create_extension('rum', database=database)

    # Step 2. Three short documents. to_tsvector('english', text) splits the text
    # into normalised words (lexemes): it lower-cases them, drops common words such
    # as "with" and "from", and stems the rest, so "ranking" is stored as 'rank'.
    # The tsvector column holds those lexemes with their positions in the text.
    pg.psql("""
        create table docs (id int, body tsvector);
        insert into docs values
            (1, to_tsvector('english', 'postgres full text search with ranking')),
            (2, to_tsvector('english', 'ranking pages by distance from a query')),
            (3, to_tsvector('english', 'unrelated note about tea'));
        create index docs_rum on docs using rum (body rum_tsvector_ops);
    """, database=database)
    # The index uses rum_tsvector_ops, the rum operator class for tsvector columns.
    # Its operators include <=>, the distance operator used in step 3.

    # Step 3. Find documents that contain both 'ranking' and 'distance'. In
    # to_tsquery, & means AND. @@ tests whether a tsvector matches a tsquery. The
    # select list also computes body <=> query, the distance between the matching
    # words in that document. A smaller distance means the words sit closer
    # together. order by d sorts the rows by that distance.
    hits = pg.rows("""
        select id, body <=> to_tsquery('english', 'ranking & distance') as d
        from docs where body @@ to_tsquery('english', 'ranking & distance')
        order by d
    """, database=database)

    # Only document 2 contains both words. Document 1 has 'ranking' but not 'distance'.
    assert [row['id'] for row in hits] == [2]

    # Step 4. A plain match on 'tea' returns document 3.
    assert pg.rows("select id from docs where body @@ to_tsquery('english', 'tea')",
                   database=database) == [{'id': 3}]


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
