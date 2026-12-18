"""btree_gin: B-tree operator classes for GIN indexes.

Use it when one GIN index has to cover a scalar column next to an array or
jsonb column, for example a category and a tag list filtered together. GIN
cannot index plain scalars on its own, so btree_gin supplies them.
"""


def run(pg, database):
    pg.create_extension('btree_gin', database=database)
    pg.psql("""
        create table articles (id int primary key, category text, tags text[]);
        insert into articles values
            (1, 'books', '{sale,new}'),
            (2, 'books', '{used}'),
            (3, 'games', '{sale}'),
            (4, 'games', '{new,sale}');
        create index articles_cat_tags on articles using gin (category, tags);
    """, database=database)

    rows = pg.rows("""
        select id from articles
        where category = 'games' and tags @> array['sale']
        order by id
    """, database=database)
    assert [row['id'] for row in rows] == [3, 4]
    return rows
