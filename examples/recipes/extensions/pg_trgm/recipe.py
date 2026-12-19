"""pg_trgm: fuzzy text search by trigram similarity.

It splits each string into three character groups and scores two strings by the
groups they share. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('pg_trgm', database=database)

    # Step 2. Four product names and a GIN index built with gin_trgm_ops, the
    # operator class that lets the index hold trigrams. The index serves both the
    # similarity operator and the LIKE and ILIKE searches below.
    pg.psql("""
        create table products (name text);
        insert into products values ('PostgreSQL'), ('Postgres embedded'), ('MySQL'), ('SQLite');
        create index products_name_trgm on products using gin (name gin_trgm_ops);
    """, database=database)

    # Step 3. "Did you mean" for a misspelling. The % operator keeps rows whose
    # similarity to the search string reaches the threshold, which is 0.3 by
    # default. similarity() returns a number from 0 to 1, rounded here for display,
    # and the rows are sorted best first.
    matches = pg.rows("""
        select name, round(similarity(name, 'postgrs')::numeric, 2) as score
        from products where name % 'postgrs' order by score desc
    """, database=database)
    assert [row['name'] for row in matches][0] == 'PostgreSQL'

    # Step 4. Unanchored ILIKE, which a plain B-tree index cannot serve. The GIN
    # trigram index can, because the pattern's trigrams are in the index. The
    # recipe checks the returned rows, not the plan. The ORDER BY depends on the
    # database collation. The collation here is C, which sorts by code point, so
    # 'PostgreSQL' comes before 'Postgres embedded'.
    assert pg.rows("select name from products where name ilike '%gres%' order by name",
                   database=database) == [{'name': 'PostgreSQL'}, {'name': 'Postgres embedded'}]
    return matches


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
