"""btree_gin: B-tree operator classes for GIN indexes.

Lets one GIN index cover a scalar category column next to an array of tags.
The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('btree_gin', database=database)

    # Step 2. Four articles, each with a scalar category and a text[] of tags.
    # The GIN index covers both columns at once. GIN has built-in support for
    # arrays but not for plain text, so btree_gin supplies the text operator
    # class that lets category sit in the same index.
    pg.psql("""
        create table articles (id int primary key, category text, tags text[]);
        insert into articles values
            (1, 'books', '{sale,new}'),
            (2, 'books', '{used}'),
            (3, 'games', '{sale}'),
            (4, 'games', '{new,sale}');
        create index articles_cat_tags on articles using gin (category, tags);
    """, database=database)

    # Step 3. Filter on both columns. The = test is on the scalar category, and
    # @> is the array "contains" operator: the left array holds every element of
    # the right one. Rows 3 and 4 are the games tagged 'sale'.
    rows = pg.rows("""
        select id from articles
        where category = 'games' and tags @> array['sale']
        order by id
    """, database=database)
    # Step 4. Only the ids are compared, so the check reads the result rows directly.
    assert [row['id'] for row in rows] == [3, 4]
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
