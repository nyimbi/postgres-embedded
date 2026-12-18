"""moddatetime: stamp a column with the time of each update.

Use it for ``updated_at`` columns. The trigger writes the current timestamp
into the named column on every UPDATE, so the application never has to
remember to set it.
"""


def run(pg, database):
    pg.create_extension('moddatetime', database=database)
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

    rows = pg.rows("""
        select body, updated_at > timestamptz '2000-01-01 00:00:00+00' as stamped
        from articles where id = 1
    """, database=database)
    assert rows == [{'body': 'published', 'stamped': True}]
    return rows
