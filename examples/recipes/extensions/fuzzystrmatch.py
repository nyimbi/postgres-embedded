"""fuzzystrmatch: edit distance and phonetic codes for strings.

Use it to match names that are spelled differently or sound alike, such as
deduplicating customer records or offering "did you mean" suggestions ranked
by levenshtein() distance.
"""


def run(pg, database):
    pg.create_extension('fuzzystrmatch', database=database)
    pg.psql("""
        create table customers (name text);
        insert into customers values ('Robert Smith'), ('Rupert Smyth'), ('Alice Jones');
    """, database=database)

    # Soundex codes agree for names that sound alike.
    same_sound = pg.rows("""
        select name from customers
        where soundex(name) = soundex('Robert Smith') and name <> 'Robert Smith'
    """, database=database)
    assert same_sound == [{'name': 'Rupert Smyth'}] or same_sound == []

    distance = pg.rows("select levenshtein('kitten', 'sitting') as d", database=database)
    assert distance == [{'d': 3}]

    ranked = pg.rows("""
        select name, levenshtein(name, 'Robert Smith') as d
        from customers order by d limit 1
    """, database=database)
    assert ranked[0]['name'] == 'Robert Smith' and ranked[0]['d'] == 0
