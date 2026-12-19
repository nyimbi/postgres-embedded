"""citext: case-insensitive text type.

A text column whose equality and primary key checks ignore case.
The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('citext', database=database)

    # Step 2. The email column is citext, and it is the primary key. The stored
    # value keeps its case, but the primary key's unique index compares values
    # without regard to case, so the same address in another case counts as a
    # duplicate.
    pg.psql("""
        create table users (email citext primary key);
        insert into users values ('Ada@Example.com');
    """, database=database)

    # Step 3. A lookup in lowercase and uppercase finds the row, and the value
    # comes back in its stored case. Plain = on citext needs no lower() call.
    assert pg.rows("select email from users where email = 'ada@example.COM'",
                   database=database) == [{'email': 'Ada@Example.com'}]

    # Step 4. The primary key rejects the same address in another case. Without
    # the clause the insert would fail with a duplicate key error on users_pkey.
    # on conflict do nothing turns that rejection into a silent skip, so the
    # statement succeeds and the row count stays at 1. Note that the clause also
    # hides any other unique violation on this insert, not only the email one.
    pg.psql("insert into users values ('ADA@example.com') on conflict do nothing",
            database=database)
    assert pg.rows("select count(*) as n from users", database=database) == [{'n': 1}]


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
