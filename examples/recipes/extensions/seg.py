"""seg: line segments and ranges of floating-point numbers.

Use it for measurement ranges such as temperature bands or price ranges, where
you need containment and overlap tests with the usual range operators and a
GiST index.
"""


def run(pg, database):
    pg.create_extension('seg', database=database)
    pg.psql("""
        create table bands (name text, range seg);
        insert into bands values
            ('cold', '-10 .. 5'),
            ('mild', '5 .. 18'),
            ('warm', '18 .. 30');
        create index bands_range on bands using gist (range);
    """, database=database)

    assert pg.rows("select name from bands where range @> '12'::seg order by name",
                   database=database) == [{'name': 'mild'}]
    assert pg.rows("select name from bands where range && '4 .. 6'::seg order by name",
                   database=database) == [{'name': 'cold'}, {'name': 'mild'}]
    assert pg.rows("select '19 .. 20'::seg <@ '18 .. 30'::seg as inside", database=database) == [
        {'inside': True}]
