"""pg_stat_statements: count calls and time spent per normalized query.

Use it to find which statements dominate a workload: sort by total time to
find the expensive ones, or by calls to find chatty code paths. Constants are
replaced by parameters, so one query shape is one row.
"""

PRELOAD = ['pg_stat_statements']


def run(pg, database):
    pg.create_extension('pg_stat_statements', database=database)
    pg.psql("""
        create table probe_events (id int);
        insert into probe_events select g from generate_series(1, 50) g;
    """, database=database)

    # Three executions of one query shape with different constants.
    for threshold in (10, 20, 30):
        pg.psql(f'select count(*) from probe_events where id > {threshold}', database=database)

    rows = pg.rows("""
        select calls from pg_stat_statements
        where dbid = (select oid from pg_database where datname = current_database())
          and query like 'select count(*) from probe_events%'
    """, database=database)
    assert sum(row['calls'] for row in rows) >= 3, rows
    return rows
