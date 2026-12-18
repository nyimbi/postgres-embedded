"""unaccent: remove diacritics from text.

Use it so that searches for "hotel" also match "Hôtel", either by normalising
stored values or by putting the unaccent dictionary in a text search
configuration.
"""


def run(pg, database):
    pg.create_extension('unaccent', database=database)
    assert pg.rows("select unaccent('Hôtel Café Zoë') as v", database=database) == [
        {'v': 'Hotel Cafe Zoe'}]

    pg.psql("""
        create text search configuration accent_simple (copy = simple);
        alter text search configuration accent_simple
            alter mapping for hword, hword_part, word with unaccent, simple;
        create table places (name text);
        insert into places values ('Hôtel du Lac'), ('Café Noir'), ('Museum');
    """, database=database)

    found = pg.rows("""
        select name from places
        where to_tsvector('accent_simple', name) @@ to_tsquery('accent_simple', 'hotel')
    """, database=database)
    assert found == [{'name': 'Hôtel du Lac'}]
