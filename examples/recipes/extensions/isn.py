"""isn: validated product numbers (ISBN, ISMN, ISSN, EAN13, UPC).

Use it to store book, journal and retail codes with check-digit validation
enforced by the column type, and to compare ISBN-10 and ISBN-13 forms of the
same book.
"""


def run(pg, database):
    pg.create_extension('isn', database=database)
    pg.psql("""
        create table books (isbn isbn13 primary key, title text);
        insert into books values ('978-0-14-044926-6', 'The Histories');
    """, database=database)

    # An ISBN-10 converts to its ISBN-13 form and matches the stored row.
    assert pg.rows("select title from books where isbn = '0140449264'::isbn::isbn13",
                   database=database) == [{'title': 'The Histories'}]
    # A bad check digit is rejected by the type itself.
    assert pg.rows("select pg_input_is_valid('0140449265', 'isbn') as ok",
                   database=database) == [{'ok': False}]
