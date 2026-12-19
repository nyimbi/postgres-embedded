"""isn: validated product numbers (ISBN, ISMN, ISSN, EAN13, UPC).

Stores book and retail codes in types that reject a bad check digit, and
converts ISBN-10 to ISBN-13. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('isn', database=database)

    # Step 2. The primary key is an isbn13, so every stored code is checked when
    # it is written. The ISBN-13 is written with hyphens, which the type accepts.
    pg.psql("""
        create table books (isbn isbn13 primary key, title text);
        insert into books values ('978-0-14-044926-6', 'The Histories');
    """, database=database)

    # Step 3. Look the book up by its ISBN-10. The ::isbn cast reads the ten-digit
    # form, and ::isbn13 converts it to the 13-digit form that the column stores.
    # The row is found, so the converted value equals the stored one.
    assert pg.rows("select title from books where isbn = '0140449264'::isbn::isbn13",
                   database=database) == [{'title': 'The Histories'}]
    # Step 4. Check a number with a wrong last digit. pg_input_is_valid(text, type)
    # (PostgreSQL 16 and later) returns false instead of raising an error, so the
    # recipe can test the rejection without catching an exception.
    assert pg.rows("select pg_input_is_valid('0140449265', 'isbn') as ok",
                   database=database) == [{'ok': False}]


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
