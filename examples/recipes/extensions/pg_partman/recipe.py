"""pg_partman: create and maintain time or id based partitions.

It creates the child tables of a partitioned table ahead of time, so inserts do
not hit a missing partition. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. pg_partman lives in its own schema. The schema must exist before
    # create_extension can place the extension's objects in it.
    pg.psql('create schema partman;', database=database)
    pg.create_extension('pg_partman', schema='partman', database=database)

    # Step 2. A parent table partitioned by range on id, then create_parent to
    # premake child tables every 1000 ids. p_control names the column to split on,
    # and p_interval is the width of each range, written as text.
    pg.psql("""
        create table public.events (id bigint not null, payload text) partition by range (id);
        select partman.create_parent(p_parent_table => 'public.events', p_control => 'id', p_interval => '1000');
    """, database=database)

    # Step 3. pg_inherits lists the tables that inherit from events, which for a
    # partitioned table are its partitions. The count includes the default
    # partition, so the assertion only requires at least two.
    children = pg.rows("select count(*) as n from pg_inherits where inhparent = 'public.events'::regclass",
                       database=database)[0]['n']
    assert children >= 2, children

    # Step 4. Insert ids 1 and 1500. They fall in the premade ranges 0 to 999 and
    # 1000 to 1999, so both should land in those children, not in the default.
    pg.psql("insert into public.events values (1, 'a'), (1500, 'b');", database=database)

    # Step 5. Count through the parent. Every row should be visible through it,
    # so a count of 2 shows that neither insert was lost.
    total = pg.rows('select count(*) as n from public.events', database=database)[0]['n']
    assert total == 2, total
    return children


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
