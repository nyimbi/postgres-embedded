"""refint: referential integrity as trigger functions.

Enforces a parent and child relationship with two trigger functions. Only use it
where a schema already depends on it: the PostgreSQL manual says foreign keys
superseded it and the module will be removed in PostgreSQL 20. The walkthrough
is in README.md.
"""

import postgres_embedded

from postgres_embedded import PsqlError


def run(pg, database):
    # Step 1. Load the refint module into the recipe's database. It provides the
    # two trigger functions, check_primary_key and check_foreign_key.
    pg.create_extension('refint', database=database)

    # Step 2. A parent table, a child table, and a trigger on each side that
    # enforces the link. A real foreign key would be one constraint; the trigger
    # version is two triggers, one on each table.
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

    # Step 3. Insert a child that points at a parent that does not exist. The
    # child-side trigger looks up parent id 99, finds nothing, and raises an error.
    # pg.psql raises PsqlError when psql exits non-zero, so the recipe catches it
    # and checks the message in stderr. If no error is raised, the trigger did not
    # work, and the recipe fails.
    try:
        pg.psql('insert into child (parent_id) values (99)', database=database)
    except PsqlError as error:
        assert 'tuple references non-existent key' in error.stderr, error.stderr
    else:
        raise AssertionError('a child row without a parent was accepted')

    # Step 4. Delete parent 1 while child 1 still refers to it. The parent-side
    # trigger uses the 'restrict' action, so it raises an error and the delete is
    # rolled back. This is the same pattern as step 3, with the parent-side
    # trigger doing the check.
    try:
        pg.psql('delete from parent where id = 1', database=database)
    except PsqlError as error:
        assert 'tuple is referenced in' in error.stderr, error.stderr
    else:
        raise AssertionError('a parent with children was deleted under restrict')

    # Step 5. Parent 2 has no children, so deleting it succeeds. Only parent 1 remains.
    pg.psql('delete from parent where id = 2', database=database)
    remaining = pg.rows('select id from parent order by id', database=database)
    assert remaining == [{'id': 1}]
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
