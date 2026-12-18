"""citext: case-insensitive text type.

Use it for email addresses and usernames that must be unique regardless of
case, so equality, primary keys and unique constraints ignore case without
lower() calls in every query.
"""


def run(pg, database):
    pg.create_extension('citext', database=database)
    pg.psql("""
        create table users (email citext primary key);
        insert into users values ('Ada@Example.com');
    """, database=database)

    assert pg.rows("select email from users where email = 'ada@example.COM'",
                   database=database) == [{'email': 'Ada@Example.com'}]
    # The unique index rejects the same address in another case.
    pg.psql("insert into users values ('ADA@example.com') on conflict do nothing",
            database=database)
    assert pg.rows("select count(*) as n from users", database=database) == [{'n': 1}]
