"""tsm_system_rows: TABLESAMPLE SYSTEM_ROWS for an exact-size random sample.

Use it to pull a fixed number of rows from a large table for previews,
profiling or test data, where plain TABLESAMPLE SYSTEM(percent) would give
an unpredictable count. It samples whole pages, so the rows are clustered by
page, which is fine for previews but not for unbiased statistics.
"""


def run(pg, database):
    pg.create_extension('tsm_system_rows', database=database)
    pg.psql("""
        create table readings as select g as id, g % 97 as sensor
        from generate_series(1, 20000) g;
    """, database=database)

    sample = pg.rows('select id from readings tablesample system_rows(100)', database=database)
    assert len(sample) == 100
    assert len({row['id'] for row in sample}) == 100
    return len(sample)
