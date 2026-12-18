"""pg_buffercache: see what is in PostgreSQL's shared buffer cache.

Use it to check whether a hot table is resident in shared_buffers, how much
of it is dirty, or how the cache compares with the working set. The view
scans the whole buffer pool, so query it on demand rather than from a hot
path.
"""


def run(pg, database):
    pg.create_extension('pg_buffercache', database=database)
    pg.psql('create table cached_rows as select g as id from generate_series(1, 1000) g',
            database=database)

    resident = pg.rows("""
        select count(*) as buffers, count(*) filter (where isdirty) as dirty
        from pg_buffercache
        where reldatabase = (select oid from pg_database where datname = current_database())
          and relfilenode = pg_relation_filenode('cached_rows'::regclass)
    """, database=database)
    assert resident[0]['buffers'] > 0
    assert 0 <= resident[0]['dirty'] <= resident[0]['buffers']
    return resident
