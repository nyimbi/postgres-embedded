"""ltree: hierarchical label paths.

Stores a category tree as dotted paths and answers subtree and ancestor queries
with a GiST index. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('ltree', database=database)

    # Step 2. Five categories. Each path is an ltree, where dots separate the
    # labels, so Top.Science.Astronomy is three levels deep. The primary key on
    # path is a btree index, and the GiST index is added for subtree queries.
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

    # Step 3. "Which categories sit under Top.Science?"  <@ reads "is a descendant
    # of, or equal to". The path Top.Science matches itself, and Top.Hobbies does
    # not match. Ordering by path lists the parent before its children.
    subtree = pg.rows("select label from categories where path <@ 'Top.Science' order by path",
                      database=database)
    assert [row['label'] for row in subtree] == ['Science', 'Astronomy', 'Cosmology']

    # Step 4. "Which categories are ancestors of Cosmology?"  @> reads "is an
    # ancestor of, or equal to". nlevel(path) counts the labels in a path, so Top
    # is at depth 1 and Cosmology at depth 4. The row for Cosmology matches itself.
    depth = pg.rows("""
        select label, nlevel(path) as depth from categories
        where path @> 'Top.Science.Astronomy.Cosmology'::ltree order by depth
    """, database=database)
    assert [row['depth'] for row in depth] == [1, 2, 3, 4]

    # Step 5. subpath(path, offset, length) takes labels from a path. The offset
    # is zero-based, so offset 1 starts at Science, and length 2 keeps two labels.
    assert pg.rows("select subpath('Top.Science.Astronomy', 1, 2)::text as p",
                   database=database) == [{'p': 'Science.Astronomy'}]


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
