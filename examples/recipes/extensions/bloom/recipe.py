"""bloom: signature index for equality filters across many columns.

One lossy index covers equality tests on any mix of four columns.
The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('bloom', database=database)

    # Step 2. A table of 20000 rows whose columns repeat on different cycles
    # (i % 100, i % 37, i % 11, i), so the filters below select a known subset.
    # The index options set the signature size. length = 80 is the signature
    # width in bits. col1 to col4 give the number of bits each column hashes
    # into the signature: a and b get 2 bits and c and d get 4. analyze gathers
    # row statistics so the planner costs the index against real counts.
    pg.psql("""
        create table events (a int, b int, c int, d int);
        insert into events select i % 100, i % 37, i % 11, i from generate_series(1, 20000) i;
        create index events_bloom on events using bloom (a, b, c, d)
            with (length = 80, col1 = 2, col2 = 2, col3 = 4, col4 = 4);
        analyze events;
    """, database=database)

    # Step 3. A query on two of the four columns. A bloom index serves any subset
    # of its columns, so it can answer this filter. The count is checked against
    # the same arithmetic in Python: i runs from 1 to 20000, and the filter keeps
    # the rows where i % 100 is 5 and i % 11 is 3.
    count = pg.rows('select count(*) as n from events where a = 5 and c = 3',
                    database=database)[0]['n']
    expected = sum(1 for i in range(1, 20001) if i % 100 == 5 and i % 11 == 3)
    assert count == expected

    # Step 4. Check that the planner uses the index. The table is small, so the
    # planner might choose a sequential scan on its own. set enable_seqscan = off
    # discourages that for this session, so the plan shows whether the index can
    # serve the query. explain (costs off) prints the plan shape without cost
    # numbers, which keeps the output stable. This setting is a test device, not
    # something to leave on in production.
    plan = pg.psql("""
        set enable_seqscan = off;
        explain (costs off) select * from events where b = 7 and d = 14;
    """, database=database, tuples_only=True)
    assert 'events_bloom' in plan
    return count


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
