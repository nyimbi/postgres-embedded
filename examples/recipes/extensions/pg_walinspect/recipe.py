"""pg_walinspect: read write-ahead log records with SQL.

Lists the WAL records a batch of statements wrote, without shell access to
pg_waldump. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database. Its functions
    # read the server's WAL files, so by default only superusers and members of
    # pg_read_server_files may call them. The embedded test server runs as one.
    pg.create_extension('pg_walinspect', database=database)

    # Step 2. Create the table first, so that its DDL is outside the window we
    # inspect. Then record the current WAL write position as the window's start.
    pg.psql('create table ledger (id int, amount numeric);', database=database)

    # pg_current_wal_lsn() returns the current WAL write location as an LSN (log
    # sequence number), a pg_lsn value. ::text turns it into a plain string,
    # which is how the Python side carries it.
    start = pg.rows('select pg_current_wal_lsn()::text as lsn', database=database)[0]['lsn']

    # Step 3. Insert 100 rows, then record the end of the window. generate_series
    # produces the integers 1 to 100; g * 1.5 makes the numeric amount.
    pg.psql('insert into ledger select g, g * 1.5 from generate_series(1, 100) g;', database=database)
    end = pg.rows('select pg_current_wal_lsn()::text as lsn', database=database)[0]['lsn']

    # Step 4. Count the records between the two LSNs, grouped by resource_manager,
    # the subsystem that wrote each record (for example Heap for table changes
    # and Transaction for commits). pg_get_wal_records_info(start, end) returns
    # one row per WAL record in the window.
    #
    # LSNs travel as text and are cast to pg_lsn by the function signature.
    # In the query, :'start' and :'end' are psql variables; the quotes make
    # psql send each value as a string literal.
    counts = {row['resource_manager']: row['n'] for row in pg.rows("""
        select resource_manager, count(*) as n
        from pg_get_wal_records_info(:'start', :'end')
        group by resource_manager
    """, variables={'start': start, 'end': end}, database=database)}

    # Step 5. The insert must have written heap records. The dict is shown in
    # the failure message so a miss is easy to read.
    assert counts.get('Heap', 0) > 0, counts
    return counts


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
