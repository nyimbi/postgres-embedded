"""dblink: run SQL on another PostgreSQL database from inside a query.

Opens a connection for each call and reads or writes a remote database.
The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('dblink', database=database)

    # Step 2. The connection string for the recipe's database. The "remote" is
    # this same server, a loopback, so no second server is needed. The audit_log
    # table is created here so that both connections can see it.
    uri = pg.get_uri(database=database)
    pg.psql('create table audit_log (id int, note text);', database=database)

    # Step 3. dblink_exec(connstr, sql) runs a statement on its own connection and
    # commits there. The write is not part of the calling statement's transaction,
    # so a rollback of the caller would not undo it. :'uri' is psql variable
    # interpolation: the wrapper passes uri through variables=, and psql quotes it
    # as a SQL string literal. Inside the SQL text, two single quotes ('') stand
    # for one quote, which is why 'from dblink' appears doubled. The function
    # returns the command status, for example 'INSERT 0 1'.
    pg.rows("select dblink_exec(:'uri', 'insert into audit_log values (1, ''from dblink'')') as status",
            variables={'uri': uri}, database=database)

    # Step 4. dblink(connstr, sql) returns a set of records, and PostgreSQL needs
    # their column names and types written out, so "as t(n bigint)" declares the
    # single column. The count runs on a fresh connection, and it sees the row
    # because the insert from step 3 already committed.
    count = pg.rows("select n from dblink(:'uri', 'select count(*) from audit_log') as t(n bigint)",
                    variables={'uri': uri}, database=database)[0]['n']
    # Step 5. The message after the comma prints the actual count if the check fails.
    assert count == 1, count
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
