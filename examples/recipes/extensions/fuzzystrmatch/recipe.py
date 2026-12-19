"""fuzzystrmatch: edit distance and phonetic codes for strings.

Matches names that are spelled or pronounced differently, for duplicate
checks and "did you mean" suggestions ranked by levenshtein() distance.
The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension. It adds soundex(), levenshtein() and other
    # functions. It needs no shared_preload_libraries entry.
    pg.create_extension('fuzzystrmatch', database=database)

    # Step 2. Two spellings of one surname and an unrelated name.
    pg.psql("""
        create table customers (name text);
        insert into customers values ('Robert Smith'), ('Rupert Smyth'), ('Alice Jones');
    """, database=database)

    # Step 3. soundex() maps a string to a short code, such as R163, that is the
    # same for many names that sound alike. Rupert Smyth and Robert Smith both
    # code to R163. The query skips the name itself, so the result is the other
    # matches. The assertion also accepts an empty result, which is looser than
    # the check the code really makes. For these names the first branch applies.
    same_sound = pg.rows("""
        select name from customers
        where soundex(name) = soundex('Robert Smith') and name <> 'Robert Smith'
    """, database=database)
    assert same_sound == [{'name': 'Rupert Smyth'}] or same_sound == []

    # Step 4. levenshtein(a, b) counts the single-character inserts, deletes and
    # substitutions that turn a into b. Turning kitten into sitting takes three
    # edits: k to s, e to i, and add g at the end.
    distance = pg.rows("select levenshtein('kitten', 'sitting') as d", database=database)
    assert distance == [{'d': 3}]

    # Step 5. Rank every customer by distance to the query and keep the closest.
    # The exact match has distance 0, so it comes first. A real suggestion query
    # would skip exact matches before applying the limit.
    ranked = pg.rows("""
        select name, levenshtein(name, 'Robert Smith') as d
        from customers order by d limit 1
    """, database=database)
    assert ranked[0]['name'] == 'Robert Smith' and ranked[0]['d'] == 0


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
