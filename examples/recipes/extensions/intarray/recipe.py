"""intarray: operators and GiST/GIN indexes for int4 arrays.

Keeps id lists as integer arrays and answers set questions on them with a GIN
index. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('intarray', database=database)

    # Step 2. Four rows, each with an int[] of tag ids, and a GIN index that uses
    # the gin__int_ops operator class from intarray. The class lets the index
    # answer the @@ match below.
    pg.psql("""
        create table posts (id int primary key, tags int[]);
        insert into posts values (1, '{1,2,5}'), (2, '{2,3}'), (3, '{1,3,4}'), (4, '{5,6}');
        create index posts_tags on posts using gin (tags gin__int_ops);
    """, database=database)

    # Step 3. query_int boolean syntax: tag 1 and tag 2, or tag 6, but not tag 3.
    # @@ matches an array against a query_int expression. Rows 1 and 4 pass.
    # Rows 2 and 3 fail. Row 2 has tag 3, which the NOT excludes. Row 3 has tag 1
    # but not tag 2, and no tag 6.
    rows = pg.rows("""
        select id from posts where tags @@ '(1 & 2) | 6 & !3'::query_int order by id
    """, database=database)
    assert [row['id'] for row in rows] == [1, 4]

    # Step 4. Sorted, deduplicated form of the array, read from row 3. Row 3 is
    # already sorted and has no repeats, so this checks the shape of the result
    # rather than a change to the data.
    sorted_tags = pg.rows("select sort_asc(uniq(sort(tags))) as sorted from posts where id = 3",
                          database=database)[0]['sorted']
    assert sorted_tags == [1, 3, 4]
    # Step 5. idx(array, item) returns the 1-based position of an element. Tag 3
    # is the second element of row 2, so the answer is 2.
    assert pg.rows("select idx(tags, 3) as pos from posts where id = 2",
                   database=database)[0]['pos'] == 2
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
