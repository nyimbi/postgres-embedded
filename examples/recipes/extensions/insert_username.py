"""insert_username: record the inserting database user in a column.

Use it for audit columns such as ``created_by`` on tables that several
application roles write to. The row records who inserted it, and the
application does not have to pass the user along.
"""


def run(pg, database):
    pg.create_extension('insert_username', database=database)
    pg.psql("""
        create table audit_log (id serial primary key, event text, created_by text);
        create trigger audit_log_user before insert on audit_log
            for each row execute function insert_username('created_by');
        insert into audit_log (event) values ('login');
    """, database=database)

    me = pg.rows('select current_user as me', database=database)[0]['me']
    rows = pg.rows('select created_by from audit_log', database=database)
    assert rows == [{'created_by': me}]
    return rows
