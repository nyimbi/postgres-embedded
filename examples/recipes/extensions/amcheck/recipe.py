"""amcheck: verify that B-tree indexes are structurally sound.

Runs bt_index_check against an index and fails on the first inconsistency.
The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('amcheck', database=database)

    # Step 2. A table of 5000 rows with a B-tree index on id. generate_series(1, 5000)
    # yields the numbers 1 to 5000 as g. The only index is on id. || joins the
    # text 's' to the number g % 50.
    pg.psql("""
        create table readings (id int, sensor text);
        insert into readings select g, 's' || (g % 50) from generate_series(1, 5000) g;
        create index readings_id_idx on readings (id);
    """, database=database)

    # Step 3. Check the index. The ::regclass cast turns the index name into its
    # object id, which is what bt_index_check expects. The second argument, true,
    # is heapallindexed: it also reads the table and confirms that every visible
    # row has an entry in the index. That is slower, and it catches more.
    # bt_index_check returns void, which psql prints as a blank line. Corruption
    # raises an error instead, and the psql wrapper reports it as PsqlError.
    out = pg.psql("select bt_index_check('readings_id_idx'::regclass, true)",
                  database=database, tuples_only=True)
    # Step 4. A blank line is the only good outcome, so anything else fails here.
    assert out.strip() == ''
    return out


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
