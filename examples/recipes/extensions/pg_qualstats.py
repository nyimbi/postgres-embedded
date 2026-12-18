"""pg_qualstats: collect the WHERE-clause predicates that queries actually use.

Use it to decide which columns deserve an index: each row names a relation and
column a predicate filtered on, the operator, and how often it ran. Point it at
a staging copy of real traffic, then build the indexes the counts justify.
"""

PRELOAD = ['pg_qualstats']


def run(pg, database):
    pg.create_extension('pg_qualstats', database=database)
    pg.psql("""
        create table orders_qs (id int, customer_id int);
        insert into orders_qs select g, g % 100 from generate_series(1, 1000) g;
    """, database=database)

    # sample_rate defaults to a fraction of queries; 1 records every one.
    pg.psql("""
        set pg_qualstats.sample_rate = 1;
        select count(*) from orders_qs where customer_id = 7;
        select count(*) from orders_qs where customer_id = 8;
        select count(*) from orders_qs where customer_id = 9;
    """, database=database)

    occurences = [row['occurences'] for row in pg.rows("""
        select q.occurences
        from pg_qualstats q
        where q.lrelid = 'orders_qs'::regclass
          and q.dbid = (select oid from pg_database where datname = current_database())
    """, database=database)]
    assert sum(occurences) >= 3, occurences
    return occurences
