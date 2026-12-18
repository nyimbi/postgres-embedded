"""dblink: run SQL on another PostgreSQL database from inside a query.

Use it for one-off cross-database reads and writes in a migration or a reporting
job, where a foreign data wrapper is more setup than the task needs. Each call
opens its own connection, so keep calls out of hot paths.
"""


def run(pg, database):
    pg.create_extension('dblink', database=database)
    uri = pg.get_uri(database=database)
    pg.psql('create table audit_log (id int, note text);', database=database)

    # Loopback to the same server: the write commits on its own connection.
    pg.rows("select dblink_exec(:'uri', 'insert into audit_log values (1, ''from dblink'')') as status",
            variables={'uri': uri}, database=database)
    count = pg.rows("select n from dblink(:'uri', 'select count(*) from audit_log') as t(n bigint)",
                    variables={'uri': uri}, database=database)[0]['n']
    assert count == 1, count
    return count
