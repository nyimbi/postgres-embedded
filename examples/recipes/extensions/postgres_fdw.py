"""postgres_fdw: query tables on another PostgreSQL server as if they were local.

Use it when a reporting schema needs live access to tables in another
database, such as an operational database or a sibling service. WHERE clauses
and aggregates are pushed to the remote server, so only the result crosses the
network.
"""


def run(pg, database):
    pg.create_extension('postgres_fdw', database=database)
    env = pg.env(database)
    pg.psql("""
        create schema remote_side;
        create table remote_side.invoices (id int, amount numeric);
        insert into remote_side.invoices select g, g * 10 from generate_series(1, 20) g;
        create server loopback foreign data wrapper postgres_fdw
            options (host :'host', port :'port', dbname :'db');
        create user mapping for current_user server loopback options (user :'user');
        create foreign table invoices_remote (id int, amount numeric)
            server loopback options (schema_name 'remote_side', table_name 'invoices');
    """, variables={'host': env['PGHOST'], 'port': env['PGPORT'], 'db': database, 'user': env['PGUSER']}, database=database)

    totals = pg.rows('select count(*) as n, sum(amount)::int as total from invoices_remote where id > 10',
                     database=database)[0]
    assert totals == {'n': 10, 'total': 1550}, totals
    return totals
