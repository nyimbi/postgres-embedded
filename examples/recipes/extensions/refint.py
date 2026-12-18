"""refint: referential integrity as trigger functions.

check_primary_key and check_foreign_key are the trigger-based form of a
foreign key. Use them only where a schema already depends on them, such as a
migration from an old trigger-based design. New schemas should use foreign
key constraints, which are faster and visible to the planner.
"""

from postgres_embedded import PsqlError


def run(pg, database):
    pg.create_extension('refint', database=database)
    pg.psql("""
        create table parent (id int primary key);
        create table child (id serial primary key, parent_id int);

        -- Both must be AFTER triggers. Child side: (foreign key column,
        -- referenced table, referenced column).
        create trigger child_refint after insert or update on child
            for each row execute function check_primary_key('parent_id', 'parent', 'id');

        -- Parent side: (number of keys, action, key column, referencing
        -- table, referencing column).
        create trigger parent_refint after delete or update on parent
            for each row execute function check_foreign_key(1, 'restrict', 'id', 'child', 'parent_id');

        insert into parent values (1), (2);
        insert into child (parent_id) values (1);
    """, database=database)

    try:
        pg.psql('insert into child (parent_id) values (99)', database=database)
    except PsqlError as error:
        assert 'tuple references non-existent key' in error.stderr, error.stderr
    else:
        raise AssertionError('a child row without a parent was accepted')

    try:
        pg.psql('delete from parent where id = 1', database=database)
    except PsqlError as error:
        assert 'tuple is referenced in' in error.stderr, error.stderr
    else:
        raise AssertionError('a parent with children was deleted under restrict')

    pg.psql('delete from parent where id = 2', database=database)
    remaining = pg.rows('select id from parent order by id', database=database)
    assert remaining == [{'id': 1}]
    return remaining
