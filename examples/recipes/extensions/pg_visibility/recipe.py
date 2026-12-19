"""pg_visibility: inspect the visibility map of a table.

It reports which pages VACUUM has marked all-visible and all-frozen. The
walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('pg_visibility', database=database)

    # Step 2. A 2000 row table that nothing will change afterwards. VACUUM FREEZE
    # then sets both visibility bits on every page. Plain VACUUM sets all-visible,
    # and FREEZE also sets all-frozen.
    pg.psql("""
        create table sensor_log as select g as id from generate_series(1, 2000) g;
        vacuum (freeze) sensor_log;
    """, database=database)

    # Step 3. pg_visibility_map_summary returns two counts over the table's pages:
    # how many are all-visible and how many are all-frozen.
    summary = pg.rows("select all_visible, all_frozen from pg_visibility_map_summary('sensor_log')",
                      database=database)

    # Step 4. relpages in pg_class is the table's page count, as last recorded by
    # VACUUM or ANALYZE. It is the figure the counts are compared with.
    pages = pg.rows("select relpages from pg_class where oid = 'sensor_log'::regclass",
                    database=database)

    # Step 5. The table must have pages, and every one must be all-visible and
    # all-frozen. A count below relpages would mean some page was not vacuumed
    # into the map.
    # A static table that has been vacuumed has every page all-visible.
    assert pages[0]['relpages'] > 0
    assert summary[0]['all_visible'] == pages[0]['relpages']
    assert summary[0]['all_frozen'] == pages[0]['relpages']
    return summary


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
