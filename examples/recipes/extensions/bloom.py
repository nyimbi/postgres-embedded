"""bloom: signature index for equality filters across many columns.

Use it on wide tables that are filtered by any combination of equality
tests on several columns, where one B-tree per column would cost too much
space. A bloom index is lossy: it returns candidate rows and PostgreSQL
rechecks them against the heap, so results stay exact.
"""


def run(pg, database):
    pg.create_extension('bloom', database=database)
    pg.psql("""
        create table events (a int, b int, c int, d int);
        insert into events select i % 100, i % 37, i % 11, i from generate_series(1, 20000) i;
        create index events_bloom on events using bloom (a, b, c, d)
            with (length = 80, col1 = 2, col2 = 2, col3 = 4, col4 = 4);
        analyze events;
    """, database=database)

    # The index serves any subset of the columns in the WHERE clause.
    count = pg.rows('select count(*) as n from events where a = 5 and c = 3',
                    database=database)[0]['n']
    expected = sum(1 for i in range(1, 20001) if i % 100 == 5 and i % 11 == 3)
    assert count == expected

    plan = pg.psql("""
        set enable_seqscan = off;
        explain (costs off) select * from events where b = 7 and d = 14;
    """, database=database, tuples_only=True)
    assert 'events_bloom' in plan
    return count
