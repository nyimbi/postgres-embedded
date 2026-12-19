"""pg_surgery: freeze or remove individual tuples in a damaged table.

It works on single rows, identified by their physical location, when a table
cannot be vacuumed. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('pg_surgery', database=database)

    # Step 2. A five row table. The table is healthy, so the functions below are
    # shown on working rows, which makes the effect easy to check.
    pg.psql("""
        create table orders (id int, note text);
        insert into orders select g, 'row ' || g from generate_series(1, 5) g;
    """, database=database)

    # Helper. Each row has a ctid, its (page, offset) location in the heap. The
    # surgery functions address rows by ctid, not by primary key, so the recipe
    # looks it up first. The value comes back as text such as '(0,3)'.
    def tid_of(order_id):
        return pg.rows(f'select ctid::text as tid from orders where id = {order_id}',
                       database=database)[0]['tid']

    # Step 3. heap_force_freeze takes the table and an array of tids. It marks
    # those tuples as frozen, so VACUUM no longer needs to check them. Row 1 is
    # frozen here and stays in the table.
    # The functions take the tuple identifiers (page, offset) as a tid array.
    pg.psql(f"select heap_force_freeze('orders'::regclass, array['{tid_of(1)}'::tid])",
            database=database)

    # Step 4. heap_force_kill marks the listed tuples dead without reading their
    # contents. This is irreversible, so the recipe uses it only on a copy of the
    # data. Row 3 is removed here.
    pg.psql(f"select heap_force_kill('orders'::regclass, array['{tid_of(3)}'::tid])",
            database=database)

    # Step 5. The remaining ids should be 1, 2, 4 and 5. Row 3 is gone and row 1 is
    # still visible, so the freeze did not hide or drop it.
    remaining = [row['id'] for row in pg.rows('select id from orders order by id', database=database)]
    assert remaining == [1, 2, 4, 5], remaining
    return remaining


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
