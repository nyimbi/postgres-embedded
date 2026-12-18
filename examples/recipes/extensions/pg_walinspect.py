"""pg_walinspect: read write-ahead log records with SQL.

Use it to see which WAL records a statement produced, to size the WAL a batch
job writes, or to debug replication without shell access to pg_waldump.
"""


def run(pg, database):
    pg.create_extension('pg_walinspect', database=database)
    pg.psql('create table ledger (id int, amount numeric);', database=database)

    start = pg.rows('select pg_current_wal_lsn()::text as lsn', database=database)[0]['lsn']
    pg.psql('insert into ledger select g, g * 1.5 from generate_series(1, 100) g;', database=database)
    end = pg.rows('select pg_current_wal_lsn()::text as lsn', database=database)[0]['lsn']

    # LSNs travel as text and are cast to pg_lsn by the function signature.
    counts = {row['resource_manager']: row['n'] for row in pg.rows("""
        select resource_manager, count(*) as n
        from pg_get_wal_records_info(:'start', :'end')
        group by resource_manager
    """, variables={'start': start, 'end': end}, database=database)}
    assert counts.get('Heap', 0) > 0, counts
    return counts
