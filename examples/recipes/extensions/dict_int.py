"""dict_int: text search dictionary for integers.

Use it to cap how much of a very long digit string (an account or serial
number) is indexed, or to drop the sign so that -42 and 42 are one token.
"""


def run(pg, database):
    pg.create_extension('dict_int', database=database)
    # The extension creates a dictionary named intdict with maxlen 6 and
    # absval off; change its parameters to suit the data.
    assert pg.rows("select ts_lexize('intdict', '12345678') as v", database=database) == [
        {'v': ['123456']}]
    assert pg.rows("select ts_lexize('intdict', '-42') as v", database=database) == [
        {'v': ['-42']}]
    pg.psql("alter text search dictionary intdict (maxlen = 4, absval = true)",
            database=database)
    assert pg.rows("select ts_lexize('intdict', '12345678') as v", database=database) == [
        {'v': ['1234']}]
    assert pg.rows("select ts_lexize('intdict', '-42') as v", database=database) == [
        {'v': ['42']}]
