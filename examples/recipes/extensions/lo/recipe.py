"""lo: keep large objects in step with the rows that reference them.

Pairs a column of type lo with the lo_manage trigger, which removes the large
object a row no longer references. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('lo', database=database)

    # Step 2. The body column has type lo, which is a domain over oid, so it
    # holds the OID of a large object. The trigger runs before each update or
    # delete on each row and passes the body column to lo_manage. The insert
    # creates one large object. lo_from_bytea(0, ...) asks the server to assign
    # a fresh OID, and the bytes are the document text.
    pg.psql("""
        create table documents (id int primary key, body lo);
        create trigger documents_lo before update or delete on documents
            for each row execute function lo_manage(body);
        insert into documents values (1, lo_from_bytea(0, 'first draft'::bytea));
    """, database=database)

    # Step 3. pg_largeobject_metadata has one row per large object on the server,
    # so this count is the number of live large objects. There is one after the
    # insert.
    count = 'select count(*) as n from pg_largeobject_metadata'
    assert pg.rows(count, database=database) == [{'n': 1}]

    # Step 4. Replace the body with a new large object. The trigger unlinks the
    # old one as the update runs, so the count stays at one. Without the trigger
    # it would be two.
    pg.psql("update documents set body = lo_from_bytea(0, 'second draft'::bytea) where id = 1",
            database=database)
    assert pg.rows(count, database=database) == [{'n': 1}]

    # Step 5. Delete the row. The trigger unlinks the object it referenced, so
    # no large object is left. The count goes to zero.
    pg.psql('delete from documents where id = 1', database=database)
    remaining = pg.rows(count, database=database)
    assert remaining == [{'n': 0}]
    return remaining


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
