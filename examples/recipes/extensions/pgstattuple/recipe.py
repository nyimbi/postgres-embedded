"""pgstattuple: measure live, dead and free space in a table.

Reports live tuples, dead tuples and free space, to decide whether a table needs
a VACUUM or a rewrite. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('pgstattuple', database=database)

    # Step 2. Insert 500 orders, then delete the first 200. A DELETE does not
    # remove the row from disk. It marks the row dead, so the table holds 500
    # physical tuples: 300 live and 200 dead. generate_series(1, 500) gives ids 1
    # to 500.
    pg.psql("""
        create table orders (id int, status text);
        insert into orders select g, 'new' from generate_series(1, 500) g;
        delete from orders where id <= 200;
    """, database=database)

    # Step 3. Measure before vacuuming. pgstattuple(name) reads every page of the
    # table and returns statistics. tuple_count is the number of live tuples and
    # dead_tuple_count the number of dead ones. The table name is passed as text,
    # which pgstattuple accepts. The backslash escapes are Python quoting, so the
    # SQL receives pgstattuple('orders').
    before = pg.rows('select tuple_count, dead_tuple_count from pgstattuple(\'orders\')',
                     database=database)
    assert before[0]['tuple_count'] == 300
    assert before[0]['dead_tuple_count'] > 0

    # Step 4. VACUUM removes dead tuples so their space can be reused. Measure
    # again. The live count stays at 300 and the dead count drops to 0.
    pg.psql('vacuum orders', database=database)
    after = pg.rows('select tuple_count, dead_tuple_count from pgstattuple(\'orders\')',
                    database=database)
    assert after[0]['tuple_count'] == 300
    assert after[0]['dead_tuple_count'] == 0
    return [before[0], after[0]]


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
