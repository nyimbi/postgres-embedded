"""pg_qualstats: collect the WHERE-clause predicates that queries actually use.

It records, for each predicate, the relation, the column, the operator and how
often it ran. The walkthrough is in README.md.
"""

import postgres_embedded

# Listed in shared_preload_libraries, because the extension hooks query execution
# from the moment the server starts.
PRELOAD = ['pg_qualstats']


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('pg_qualstats', database=database)

    # Step 2. A 1000 row table where customer_id cycles through 0 to 99, so the
    # filters below match a predictable number of rows.
    pg.psql("""
        create table orders_qs (id int, customer_id int);
        insert into orders_qs select g, g % 100 from generate_series(1, 1000) g;
    """, database=database)

    # Step 3. pg_qualstats.sample_rate is the fraction of queries it records. Its
    # default is a small fraction (0.01 in a check run), so the recipe sets it to 1
    # to record every query. The set and the three counts share one psql session,
    # so the setting applies to all three. Each count filters on a different
    # customer_id value, which the extension records as a separate predicate.
    pg.psql("""
        set pg_qualstats.sample_rate = 1;
        select count(*) from orders_qs where customer_id = 7;
        select count(*) from orders_qs where customer_id = 8;
        select count(*) from orders_qs where customer_id = 9;
    """, database=database)

    # Step 4. Read the counts for predicates on orders_qs. The column is spelled
    # occurences in the extension itself, and the query uses that spelling. The
    # dbid filter keeps rows from other databases on the same server out.
    occurences = [row['occurences'] for row in pg.rows("""
        select q.occurences
        from pg_qualstats q
        where q.lrelid = 'orders_qs'::regclass
          and q.dbid = (select oid from pg_database where datname = current_database())
    """, database=database)]

    # Step 5. The three queries should add up to at least three recorded
    # occurrences. The assertion sums the rows, so it does not depend on how the
    # extension groups them.
    assert sum(occurences) >= 3, occurences
    return occurences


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
