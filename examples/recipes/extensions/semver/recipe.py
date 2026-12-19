"""semver: semantic version numbers with correct ordering.

Stores versions as the semver type, so ORDER BY and comparisons follow the
semver precedence rules instead of text order. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into this recipe's own database.
    pg.create_extension('semver', database=database)

    # Step 2. One semver column and four versions, inserted out of order so
    # that the sort below does real work. '1.9.0-rc.1' is a pre-release of
    # 1.9.0, so it has to sort before 1.9.0.
    pg.psql("""
        create table releases (version semver);
        insert into releases values ('1.10.0'), ('1.9.0'), ('1.9.0-rc.1'), ('2.0.0');
    """, database=database)

    # Step 3. ORDER BY on the semver column sorts by precedence. The ::text cast
    # only changes how each value is returned, so the assertion can compare
    # plain strings.
    ordered = pg.rows("select version::text as v from releases order by version", database=database)
    assert [row['v'] for row in ordered] == ['1.9.0-rc.1', '1.9.0', '1.10.0', '2.0.0']

    # Step 4. Compare two literals. The explicit ::semver casts make both sides
    # the semver type, so < is the semver operator.
    assert pg.rows("select '1.2.3'::semver < '1.10.0'::semver as lt", database=database) == [
        {'lt': True}]

    # Step 5. Keep versions at or above 1.9.0 and take the smallest. The answer
    # is 1.9.0, because the pre-release 1.9.0-rc.1 sorts below it and is excluded.
    assert pg.rows("select version::text as v from releases where version >= '1.9.0'::semver "
                   "order by version limit 1", database=database) == [{'v': '1.9.0'}]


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
