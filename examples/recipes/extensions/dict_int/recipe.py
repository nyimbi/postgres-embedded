"""dict_int: text search dictionary for integers.

Caps how many digits of a long number are indexed, and can drop the sign so
that -42 and 42 match. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension. It creates a text search dictionary named
    # intdict with the default settings: keep at most 6 digits, keep the sign.
    pg.create_extension('dict_int', database=database)

    # Step 2. ts_lexize(dictionary, token) runs one dictionary on one token and
    # returns the lexemes it produces as an array. With the defaults, an 8-digit
    # number is cut to its first 6 digits, and the minus sign of -42 is kept.
    assert pg.rows("select ts_lexize('intdict', '12345678') as v", database=database) == [
        {'v': ['123456']}]
    assert pg.rows("select ts_lexize('intdict', '-42') as v", database=database) == [
        {'v': ['-42']}]

    # Step 3. Change the parameters to suit the data. maxlen is the number of
    # leading digits kept. absval = true takes the absolute value, which drops
    # the sign, so -42 and 42 become the same token.
    pg.psql("alter text search dictionary intdict (maxlen = 4, absval = true)",
            database=database)

    # Step 4. The same two tokens now give the shorter, unsigned forms.
    assert pg.rows("select ts_lexize('intdict', '12345678') as v", database=database) == [
        {'v': ['1234']}]
    assert pg.rows("select ts_lexize('intdict', '-42') as v", database=database) == [
        {'v': ['42']}]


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
