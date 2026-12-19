"""unaccent: remove diacritics from text.

Lets a search for "hotel" also match "Hôtel", by putting the unaccent
dictionary in a text search configuration. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into this recipe's own database. It provides the
    # unaccent() function and the unaccent text search dictionary.
    pg.create_extension('unaccent', database=database)

    # Step 2. unaccent() strips accents and leaves case alone, so 'Hôtel' becomes
    # 'Hotel'. The literal is plain UTF-8 text.
    assert pg.rows("select unaccent('Hôtel Café Zoë') as v", database=database) == [
        {'v': 'Hotel Cafe Zoe'}]

    # Step 3. copy = simple starts the new configuration from the simple one,
    # which lowercases tokens and does no stemming. alter mapping then runs
    # unaccent before simple for word tokens: word, hword (hyphenated word) and
    # hword_part (a part of one). The table holds names with and without
    # accents, so the search below has something to separate.
    pg.psql("""
        create text search configuration accent_simple (copy = simple);
        alter text search configuration accent_simple
            alter mapping for hword, hword_part, word with unaccent, simple;
        create table places (name text);
        insert into places values ('Hôtel du Lac'), ('Café Noir'), ('Museum');
    """, database=database)

    # Step 4. to_tsvector turns each stored name into lexemes and to_tsquery turns
    # the search term into a query. @@ is the match operator. Both sides use
    # accent_simple, so the accent is removed from the stored text and from 'hotel'.
    found = pg.rows("""
        select name from places
        where to_tsvector('accent_simple', name) @@ to_tsquery('accent_simple', 'hotel')
    """, database=database)

    # Step 5. Only 'Hôtel du Lac' matches. 'Café Noir' does not contain 'hotel'.
    assert found == [{'name': 'Hôtel du Lac'}]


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
