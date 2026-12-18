"""pg_surgery: freeze or remove individual tuples in a damaged table.

Use it as a last resort when VACUUM stops on a corrupt heap page and no backup
holds the rows. heap_force_kill discards a tuple without checking its contents,
so run it against a copy of the table, never against the only copy.
"""


def run(pg, database):
    pg.create_extension('pg_surgery', database=database)
    pg.psql("""
        create table orders (id int, note text);
        insert into orders select g, 'row ' || g from generate_series(1, 5) g;
    """, database=database)

    def tid_of(order_id):
        return pg.rows(f'select ctid::text as tid from orders where id = {order_id}',
                       database=database)[0]['tid']

    # The functions take the tuple identifiers (page, offset) as a tid array.
    pg.psql(f"select heap_force_freeze('orders'::regclass, array['{tid_of(1)}'::tid])",
            database=database)
    pg.psql(f"select heap_force_kill('orders'::regclass, array['{tid_of(3)}'::tid])",
            database=database)

    remaining = [row['id'] for row in pg.rows('select id from orders order by id', database=database)]
    assert remaining == [1, 2, 4, 5], remaining
    return remaining
