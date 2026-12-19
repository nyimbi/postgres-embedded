"""pg_stat_statements: count calls and time spent per normalized query.

It groups executions of the same query shape into one row. The walkthrough is in
README.md.
"""

import postgres_embedded

# Listed in shared_preload_libraries. Without it the extension collects nothing.
PRELOAD = ['pg_stat_statements']


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('pg_stat_statements', database=database)

    # Step 2. A 50 row table that gives the probe queries something to count.
    pg.psql("""
        create table probe_events (id int);
        insert into probe_events select g from generate_series(1, 50) g;
    """, database=database)

    # Step 3. Run one query shape three times with different constants. The
    # extension replaces the constant with a parameter, so all three executions
    # should be recorded under one normalized text.
    for threshold in (10, 20, 30):
        pg.psql(f'select count(*) from probe_events where id > {threshold}', database=database)

    # Step 4. Read the calls counter for that text. The dbid filter limits the
    # result to this database, since the view covers the whole server. The LIKE
    # matches the start of the normalized text, which has no constants in it.
    rows = pg.rows("""
        select calls from pg_stat_statements
        where dbid = (select oid from pg_database where datname = current_database())
          and query like 'select count(*) from probe_events%'
    """, database=database)

    # Step 5. The three executions should be counted. The assertion says at least
    # three, so calls from earlier runs on the same server would not fail it.
    assert sum(row['calls'] for row in rows) >= 3, rows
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
