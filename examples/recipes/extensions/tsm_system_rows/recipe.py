"""tsm_system_rows: TABLESAMPLE SYSTEM_ROWS for an exact-size random sample.

Pulls a fixed number of rows for previews, profiling or test data, where
TABLESAMPLE SYSTEM(percent) would give an unpredictable count. The rows cluster
by page, so the sample suits previews but not unbiased statistics. The
walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into this recipe's own database. It registers
    # the system_rows sampling method that TABLESAMPLE uses.
    pg.create_extension('tsm_system_rows', database=database)

    # Step 2. 20000 rows. g % 97 is the remainder after dividing g by 97, a second
    # column with values 0 to 96. The sample never reads it.
    pg.psql("""
        create table readings as select g as id, g % 97 as sensor
        from generate_series(1, 20000) g;
    """, database=database)

    # Step 3. TABLESAMPLE SYSTEM_ROWS(100) asks for exactly 100 rows. The sampler
    # reads whole pages chosen at random until it has 100 rows, so the rows come
    # from few pages.
    sample = pg.rows('select id from readings tablesample system_rows(100)', database=database)

    # Step 4. The sample must hold 100 rows, and all 100 ids must be distinct.
    assert len(sample) == 100
    assert len({row['id'] for row in sample}) == 100
    return len(sample)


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
