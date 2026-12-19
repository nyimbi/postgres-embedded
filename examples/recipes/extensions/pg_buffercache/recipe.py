"""pg_buffercache: see what is in PostgreSQL's shared buffer cache.

Counts the shared buffers that hold a table, and how many of them are dirty.
The view scans the whole buffer pool. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('pg_buffercache', database=database)

    # Step 2. Build a table of 1000 integers. Writing it puts its pages through
    # shared buffers, so the view has something to show for this table.
    pg.psql('create table cached_rows as select g as id from generate_series(1, 1000) g',
            database=database)

    # Step 3. pg_buffercache has one row per shared buffer. The buffers for this
    # table are the rows whose relfilenode matches the table's file number from
    # pg_relation_filenode. relfilenode alone is not unique across databases, so
    # the query also matches reldatabase to the current database's oid. The
    # count(*) filter (where isdirty) clause counts only the buffers that hold
    # changes not yet written to disk.
    resident = pg.rows("""
        select count(*) as buffers, count(*) filter (where isdirty) as dirty
        from pg_buffercache
        where reldatabase = (select oid from pg_database where datname = current_database())
          and relfilenode = pg_relation_filenode('cached_rows'::regclass)
    """, database=database)
    # Step 4. The first check shows the table has at least one buffer in the cache.
    # The second is a sanity check on the count: dirty buffers are a subset of all
    # the buffers for the table. The recipe asserts a range for dirty because
    # checkpoints and the background writer change the number over time.
    assert resident[0]['buffers'] > 0
    assert 0 <= resident[0]['dirty'] <= resident[0]['buffers']
    return resident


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
