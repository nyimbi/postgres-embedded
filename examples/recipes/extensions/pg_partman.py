"""pg_partman: create and maintain time or id based partitions.

Use it to turn a large append-only table into child tables that are created
ahead of time, so inserts never hit a missing partition. Retention and premaking
run from partman.run_maintenance(), usually scheduled with pg_cron.
"""


def run(pg, database):
    pg.psql('create schema partman;', database=database)
    pg.create_extension('pg_partman', schema='partman', database=database)
    pg.psql("""
        create table public.events (id bigint not null, payload text) partition by range (id);
        select partman.create_parent(p_parent_table => 'public.events', p_control => 'id', p_interval => '1000');
    """, database=database)

    children = pg.rows("select count(*) as n from pg_inherits where inhparent = 'public.events'::regclass",
                       database=database)[0]['n']
    assert children >= 2, children

    # Rows land in the premade partitions, not in the default catch-all.
    pg.psql("insert into public.events values (1, 'a'), (1500, 'b');", database=database)
    total = pg.rows('select count(*) as n from public.events', database=database)[0]['n']
    assert total == 2, total
    return children
