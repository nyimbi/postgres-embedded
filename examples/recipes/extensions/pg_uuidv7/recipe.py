"""pg_uuidv7: time-ordered UUID version 7 generation.

It generates UUIDs whose leading bits are a millisecond timestamp, so keys sort
by creation time. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('pg_uuidv7', database=database)

    # Step 2. A primary key whose default is uuid_generate_v7(), which the extension
    # provides. Each row gets a new key at insert time, so 50 rows give 50 keys in
    # creation order.
    pg.psql("""
        create table orders (id uuid primary key default uuid_generate_v7(), note text);
        insert into orders (note) select 'order ' || g from generate_series(1, 50) g;
    """, database=database)

    # Step 3. Sorting by key is sorting by creation time: the embedded timestamp
    # never goes backwards along the key order. lag() returns the previous row's
    # timestamp when rows are taken in key order, and the count is of rows whose
    # timestamp is smaller than the one before. Ties within one millisecond are
    # allowed, so equal timestamps do not count.
    backwards = pg.rows("""
        select count(*) as n from (
            select uuid_v7_to_timestamptz(id) as ts,
                   lag(uuid_v7_to_timestamptz(id)) over (order by id) as prev
            from orders
        ) s where ts < prev
    """, database=database)[0]['n']
    assert backwards == 0

    # Step 4. Check the version. The text form of a UUID is 8-4-4-4-12 hex digits,
    # and the version is the first digit of the third group. That is character 14
    # counting from zero, which must be '7' for a version 7 key.
    versions = pg.rows('select id from orders', database=database)
    assert all(row['id'][14] == '7' for row in versions)   # version nibble

    # Step 5. The timestamp inside each key should be within a minute either side
    # of now(). That confirms the timestamp is the clock time, not a fixed value.
    recent = pg.rows("""
        select bool_and(uuid_v7_to_timestamptz(id) between now() - interval '1 minute'
                        and now() + interval '1 minute') as ok
        from orders
    """, database=database)[0]['ok']
    assert recent is True
    return versions[0]['id']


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
