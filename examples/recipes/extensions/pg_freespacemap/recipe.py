"""pg_freespacemap: read the free space map for a table.

Reads how much room each heap page has left, as recorded after a VACUUM. The
walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('pg_freespacemap', database=database)

    # Step 2. Insert 20 rows, each with a 100-character payload. The map is kept
    # up to date by VACUUM, so the explicit vacuum makes it describe these rows
    # before the recipe reads it.
    pg.psql("""
        create table events (id int, payload text);
        insert into events select g, repeat('x', 100) from generate_series(1, 20) g;
        vacuum events;
    """, database=database)

    # Step 3. pg_freespace('events') returns one row per heap page: blkno is the
    # block number and avail is the bytes free on that page, as the map records
    # it. The map stores the value in coarse steps, so avail is an approximation.
    free = pg.rows("select blkno, avail from pg_freespace('events') order by blkno",
                   database=database)
    # 20 rows of about 130 bytes fit on one 8 kB page, with room left over.
    # The first check says the table is a single page. The second says that page
    # has some free bytes, but fewer than a full 8192-byte page.
    assert len(free) == 1
    assert 0 < free[0]['avail'] < 8192
    return free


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
