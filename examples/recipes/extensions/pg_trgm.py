"""pg_trgm: fuzzy text search by trigram similarity.

Use it for "did you mean" lookups, typo-tolerant search boxes and fast
``ILIKE '%term%'`` queries: a GIN trigram index serves both the similarity
operator ``%`` and unanchored ``LIKE``/``ILIKE`` patterns.
"""


def run(pg, database):
    pg.create_extension('pg_trgm', database=database)
    pg.psql("""
        create table products (name text);
        insert into products values ('PostgreSQL'), ('Postgres embedded'), ('MySQL'), ('SQLite');
        create index products_name_trgm on products using gin (name gin_trgm_ops);
    """, database=database)

    # Closest names to a misspelling, best match first.
    matches = pg.rows("""
        select name, round(similarity(name, 'postgrs')::numeric, 2) as score
        from products where name % 'postgrs' order by score desc
    """, database=database)
    assert [row['name'] for row in matches][0] == 'PostgreSQL'

    # The same index answers unanchored ILIKE.
    assert pg.rows("select name from products where name ilike '%gres%' order by name",
                   database=database) == [{'name': 'PostgreSQL'}, {'name': 'Postgres embedded'}]   # code-point order
    return matches
