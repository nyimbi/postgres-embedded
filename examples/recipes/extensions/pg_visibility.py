"""pg_visibility: inspect the visibility map of a table.

Use it to confirm that VACUUM has marked pages all-visible and all-frozen,
which is what lets index-only scans skip heap fetches. It is a diagnostic:
a page that is not all-visible is not a fault, it just needs a vacuum.
"""


def run(pg, database):
    pg.create_extension('pg_visibility', database=database)
    pg.psql("""
        create table sensor_log as select g as id from generate_series(1, 2000) g;
        vacuum (freeze) sensor_log;
    """, database=database)

    summary = pg.rows("select all_visible, all_frozen from pg_visibility_map_summary('sensor_log')",
                      database=database)
    pages = pg.rows("select relpages from pg_class where oid = 'sensor_log'::regclass",
                    database=database)
    # A static table that has been vacuumed has every page all-visible.
    assert pages[0]['relpages'] > 0
    assert summary[0]['all_visible'] == pages[0]['relpages']
    assert summary[0]['all_frozen'] == pages[0]['relpages']
    return summary
