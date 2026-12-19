"""insert_username: record the inserting database user in a column.

Fills an audit column such as created_by on tables that several application
roles write to, so the application does not have to pass the user along.
The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension, which provides the insert_username trigger function.
    pg.create_extension('insert_username', database=database)

    # Step 2. The trigger runs before each insert, once per row. Its argument is
    # the name of the column to fill, here created_by. The insert names only
    # event, so the trigger is the only thing that sets created_by. serial
    # gives the id column a generated value.
    pg.psql("""
        create table audit_log (id serial primary key, event text, created_by text);
        create trigger audit_log_user before insert on audit_log
            for each row execute function insert_username('created_by');
        insert into audit_log (event) values ('login');
    """, database=database)

    # Step 3. current_user is the name of the role in effect for the session.
    # The trigger writes that same name, so the row should match it. The recipe
    # runs as the server's superuser, so the name is postgres.
    me = pg.rows('select current_user as me', database=database)[0]['me']
    rows = pg.rows('select created_by from audit_log', database=database)
    assert rows == [{'created_by': me}]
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
