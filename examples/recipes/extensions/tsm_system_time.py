"""tsm_system_time: TABLESAMPLE SYSTEM_TIME for a time-boxed sample.

Use it when a query must return within a time budget and any partial answer
is acceptable, such as a dashboard estimate over a big table. The number of
rows depends on how many pages were read before the clock ran out, so treat
the result as an estimate.
"""


def run(pg, database):
    pg.create_extension('tsm_system_time', database=database)
    pg.psql("""
        create table readings as select g as id from generate_series(1, 20000) g;
    """, database=database)

    total = pg.rows('select count(*) as n from readings', database=database)[0]['n']
    sampled = pg.rows('select count(*) as n from readings tablesample system_time(50)',
                      database=database)[0]['n']
    assert 0 <= sampled <= total
    return sampled
