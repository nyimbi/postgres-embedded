"""intarray: operators and GiST/GIN indexes for int4 arrays.

Use it for tag or category id lists stored as integer arrays, where you need
set queries such as "has tag 1 and 2 but not 3" (query_int syntax) and fast
containment without a join table. Null elements are rejected, so the array
stays a clean set of ids.
"""


def run(pg, database):
    pg.create_extension('intarray', database=database)
    pg.psql("""
        create table posts (id int primary key, tags int[]);
        insert into posts values (1, '{1,2,5}'), (2, '{2,3}'), (3, '{1,3,4}'), (4, '{5,6}');
        create index posts_tags on posts using gin (tags gin__int_ops);
    """, database=database)

    # query_int boolean syntax: tag 1 and tag 2, or tag 6, but not tag 3.
    rows = pg.rows("""
        select id from posts where tags @@ '(1 & 2) | 6 & !3'::query_int order by id
    """, database=database)
    assert [row['id'] for row in rows] == [1, 4]

    # Sorted, deduplicated form of the array, and element lookup by position.
    sorted_tags = pg.rows("select sort_asc(uniq(sort(tags))) as sorted from posts where id = 3",
                          database=database)[0]['sorted']
    assert sorted_tags == [1, 3, 4]
    assert pg.rows("select idx(tags, 3) as pos from posts where id = 2",
                   database=database)[0]['pos'] == 2
    return rows
