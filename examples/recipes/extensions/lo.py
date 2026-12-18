"""lo: keep large objects in step with the rows that reference them.

Use it with a column of type lo (a domain over oid) and the lo_manage
trigger. When the row is updated or deleted, the trigger unlinks the large
object it no longer references. Without it, a deleted row leaves an orphaned
object behind in pg_largeobject_metadata.
"""


def run(pg, database):
    pg.create_extension('lo', database=database)
    pg.psql("""
        create table documents (id int primary key, body lo);
        create trigger documents_lo before update or delete on documents
            for each row execute function lo_manage(body);
        insert into documents values (1, lo_from_bytea(0, 'first draft'::bytea));
    """, database=database)

    count = 'select count(*) as n from pg_largeobject_metadata'
    assert pg.rows(count, database=database) == [{'n': 1}]

    # Replacing the object unlinks the old one, so there is still one.
    pg.psql("update documents set body = lo_from_bytea(0, 'second draft'::bytea) where id = 1",
            database=database)
    assert pg.rows(count, database=database) == [{'n': 1}]

    pg.psql('delete from documents where id = 1', database=database)
    remaining = pg.rows(count, database=database)
    assert remaining == [{'n': 0}]
    return remaining
