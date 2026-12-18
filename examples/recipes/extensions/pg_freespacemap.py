"""pg_freespacemap: read the free space map for a table.

Use it to see how much room each heap page has left for new rows, which is
what the insert path uses to pick a target page. The map is maintained by
VACUUM, so it reflects the table as of the last vacuum.
"""


def run(pg, database):
    pg.create_extension('pg_freespacemap', database=database)
    pg.psql("""
        create table events (id int, payload text);
        insert into events select g, repeat('x', 100) from generate_series(1, 20) g;
        vacuum events;
    """, database=database)

    free = pg.rows("select blkno, avail from pg_freespace('events') order by blkno",
                   database=database)
    # 20 rows of about 130 bytes fit on one 8 kB page, with room left over.
    assert len(free) == 1
    assert 0 < free[0]['avail'] < 8192
    return free
