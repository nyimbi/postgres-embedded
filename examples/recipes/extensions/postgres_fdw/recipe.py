"""postgres_fdw: query tables on another PostgreSQL server as if they were local.

Gives a schema live access to tables on another server. This recipe points the
foreign server back at the same database, so no second server is needed. The
walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the postgres_fdw foreign data wrapper into the recipe's database.
    pg.create_extension('postgres_fdw', database=database)

    # pg.env(database) returns the connection settings the server uses, including
    # PGHOST, PGPORT and PGUSER. The foreign server below needs them to connect.
    env = pg.env(database)

    # Step 2. Build the "remote" side and the foreign-table plumbing. Because the
    # foreign server points at this database, the remote table lives in the same
    # database. The query still goes over a separate client connection, as it
    # would to a real remote host.
    #
    #   create schema remote_side               a namespace for the remote table
    #   create table ... / insert ...           20 invoices, amount = id * 10
    #   create server loopback ...              a named connection target; host,
    #                                           port and dbname say where to connect
    #   create user mapping ...                 which local role connects as which
    #                                           remote user
    #   create foreign table ...                a local name for the remote table;
    #                                           schema_name and table_name point at it
    #
    # The :'host', :'port', :'db' and :'user' psql variables are filled in from the
    # variables argument below, and psql quotes each one as a string literal.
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

    # Step 3. Query the foreign table as if it were local. The WHERE clause and the
    # aggregates (count and sum) are sent to the remote server, so only the result
    # rows come back. EXPLAIN VERBOSE on this query shows the SQL that goes remote.
    # sum(amount)::int casts the numeric sum to an integer, so it compares with a
    # plain Python int.
    totals = pg.rows('select count(*) as n, sum(amount)::int as total from invoices_remote where id > 10',
                     database=database)[0]

    # Step 4. Ids 11 to 20 remain: ten rows. Their amounts are 110 to 200, which
    # sum to 1550.
    assert totals == {'n': 10, 'total': 1550}, totals
    return totals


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
