"""pg_uuidv7: time-ordered UUID version 7 generation.

Use it for primary keys that stay roughly in creation order, so B-tree
inserts append at the right edge instead of scattering across the index, and
the creation time can be read back from the key without a timestamp column.
"""


def run(pg, database):
    pg.create_extension('pg_uuidv7', database=database)
    pg.psql("""
        create table orders (id uuid primary key default uuid_generate_v7(), note text);
        insert into orders (note) select 'order ' || g from generate_series(1, 50) g;
    """, database=database)

    # Sorting by key is sorting by creation time: the embedded timestamp never
    # goes backwards along the key order (ties within one millisecond are allowed).
    backwards = pg.rows("""
        select count(*) as n from (
            select uuid_v7_to_timestamptz(id) as ts,
                   lag(uuid_v7_to_timestamptz(id)) over (order by id) as prev
            from orders
        ) s where ts < prev
    """, database=database)[0]['n']
    assert backwards == 0
    versions = pg.rows('select id from orders', database=database)
    assert all(row['id'][14] == '7' for row in versions)   # version nibble

    # The embedded timestamp is close to the clock at insert time.
    recent = pg.rows("""
        select bool_and(uuid_v7_to_timestamptz(id) between now() - interval '1 minute'
                        and now() + interval '1 minute') as ok
        from orders
    """, database=database)[0]['ok']
    assert recent is True
    return versions[0]['id']
