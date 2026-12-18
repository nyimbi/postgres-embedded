"""ltree: hierarchical label paths.

Use it for category trees, organisation charts or folder paths when you need
subtree queries (descendants, ancestors) with a GiST index instead of recursive
common table expressions.
"""


def run(pg, database):
    pg.create_extension('ltree', database=database)
    pg.psql("""
        create table categories (path ltree primary key, label text);
        insert into categories values
            ('Top', 'Top'),
            ('Top.Science', 'Science'),
            ('Top.Science.Astronomy', 'Astronomy'),
            ('Top.Science.Astronomy.Cosmology', 'Cosmology'),
            ('Top.Hobbies', 'Hobbies');
        create index categories_path on categories using gist (path);
    """, database=database)

    subtree = pg.rows("select label from categories where path <@ 'Top.Science' order by path",
                      database=database)
    assert [row['label'] for row in subtree] == ['Science', 'Astronomy', 'Cosmology']

    depth = pg.rows("""
        select label, nlevel(path) as depth from categories
        where path @> 'Top.Science.Astronomy.Cosmology'::ltree order by depth
    """, database=database)
    assert [row['depth'] for row in depth] == [1, 2, 3, 4]

    assert pg.rows("select subpath('Top.Science.Astronomy', 1, 2)::text as p",
                   database=database) == [{'p': 'Science.Astronomy'}]
