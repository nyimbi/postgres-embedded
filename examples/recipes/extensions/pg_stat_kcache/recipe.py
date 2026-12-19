"""pg_stat_kcache: operating system resource use per statement.

It adds CPU time and physical reads and writes to the statistics that
pg_stat_statements keeps. The walkthrough is in README.md.
"""

import postgres_embedded

# pg_stat_statements must come first. The harness keeps this order, because
# pg_stat_kcache keys its numbers by the query ids that pg_stat_statements assigns.
PRELOAD = ['pg_stat_statements', 'pg_stat_kcache']


def run(pg, database):
    # Step 1. Load both extensions. pg_stat_statements goes first, as in PRELOAD,
    # since pg_stat_kcache joins to it.
    pg.create_extension('pg_stat_statements', database=database)
    pg.create_extension('pg_stat_kcache', database=database)

    # Step 2. A table of 20000 rows with a 100 character body, large enough that
    # a scan of it takes measurable CPU time.
    pg.psql("create table kc_probe as select g as id, repeat('x', 100) as body from generate_series(1, 20000) g;",
            database=database)

    # Step 3. Run one statement that reads the whole table. Its body is longer than
    # 50 characters on every row, so the filter keeps all of them.
    pg.psql('select count(*) from kc_probe where length(body) > 50;', database=database)

    # Step 4. pg_stat_kcache() returns one row per statement with the OS figures.
    # Joining it to pg_stat_statements on queryid, dbid and userid attaches the
    # statement text and call count. Those three columns together identify a
    # statement, as they do inside pg_stat_statements.
    rows = pg.rows("""
        select s.calls, k.exec_reads, k.exec_user_time, k.exec_system_time
        from pg_stat_kcache() k
        join pg_stat_statements s on s.queryid = k.queryid and s.dbid = k.dbid and s.userid = k.userid
        where k.dbid = (select oid from pg_database where datname = current_database())
          and s.query like 'select count(*) from kc_probe%'
    """, database=database)

    # Step 5. The probe statement must appear with at least one call. CPU times are
    # never negative, so the other two assertions check that the figures are sane.
    # The recipe does not require any physical reads, because a warm cache can
    # serve the table without them.
    assert rows and rows[0]['calls'] >= 1, rows
    assert rows[0]['exec_user_time'] >= 0 and rows[0]['exec_system_time'] >= 0, rows
    return rows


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
