"""moddatetime: stamp a column with the time of each update.

A before-update trigger writes the current timestamp into updated_at, so the
application does not have to set it. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('moddatetime', database=database)

    # Step 2. updated_at defaults to a fixed date in 2000, so a row that has never
    # been updated shows that date and any later value is easy to tell apart. The
    # trigger fires before each UPDATE on each row and names updated_at as the
    # column to stamp. The insert runs before any update, so it takes the default.
    # The update then changes the body, and the trigger stamps the row.
    pg.psql("""
        create table articles (
            id int primary key,
            body text,
            updated_at timestamptz default '2000-01-01 00:00:00+00'
        );
        create trigger articles_moddate before update on articles
            for each row execute function moddatetime('updated_at');
        insert into articles (id, body) values (1, 'draft');
        update articles set body = 'published' where id = 1;
    """, database=database)

    # Step 3. Check the body changed and that updated_at is later than the fixed
    # 2000 default. The comparison uses the fixed date, not the clock, so the
    # result does not depend on when the test runs.
    rows = pg.rows("""
        select body, updated_at > timestamptz '2000-01-01 00:00:00+00' as stamped
        from articles where id = 1
    """, database=database)
    assert rows == [{'body': 'published', 'stamped': True}]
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
