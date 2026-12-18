"""pg_stat_kcache: operating system resource use per statement.

It sits on top of pg_stat_statements and adds the CPU time and the physical
reads and writes the kernel saw for each statement. Use it to tell CPU-bound
queries from I/O-bound ones: high user time points at the plan or the amount of
data scanned, high reads point at cache misses.
"""

PRELOAD = ['pg_stat_statements', 'pg_stat_kcache']


def run(pg, database):
    pg.create_extension('pg_stat_statements', database=database)
    pg.create_extension('pg_stat_kcache', database=database)
    pg.psql("create table kc_probe as select g as id, repeat('x', 100) as body from generate_series(1, 20000) g;",
            database=database)
    pg.psql('select count(*) from kc_probe where length(body) > 50;', database=database)

    rows = pg.rows("""
        select s.calls, k.exec_reads, k.exec_user_time, k.exec_system_time
        from pg_stat_kcache() k
        join pg_stat_statements s on s.queryid = k.queryid and s.dbid = k.dbid and s.userid = k.userid
        where k.dbid = (select oid from pg_database where datname = current_database())
          and s.query like 'select count(*) from kc_probe%'
    """, database=database)
    assert rows and rows[0]['calls'] >= 1, rows
    assert rows[0]['exec_user_time'] >= 0 and rows[0]['exec_system_time'] >= 0, rows
    return rows
