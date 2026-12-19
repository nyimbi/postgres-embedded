"""seg: line segments and ranges of floating-point numbers.

Stores intervals such as temperature bands and answers containment and overlap
questions, with a GiST index behind them. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('seg', database=database)

    # Step 2. Three bands that touch at their edges, plus a GiST index so that
    # range queries can use the index instead of reading every row.
    pg.psql("""
        create table bands (name text, range seg);
        insert into bands values
            ('cold', '-10 .. 5'),
            ('mild', '5 .. 18'),
            ('warm', '18 .. 30');
        create index bands_range on bands using gist (range);
    """, database=database)

    # Step 3. "Which band contains 12?"  @> reads "contains". The bare 12 has
    # to be cast to seg so that both sides of the operator are the same type.
    assert pg.rows("select name from bands where range @> '12'::seg order by name",
                   database=database) == [{'name': 'mild'}]

    # Step 4. "Which bands overlap 4 to 6?"  && reads "overlaps". That span
    # crosses the edge at 5, so it touches cold and mild but not warm.
    assert pg.rows("select name from bands where range && '4 .. 6'::seg order by name",
                   database=database) == [{'name': 'cold'}, {'name': 'mild'}]

    # Step 5. <@ reads "is contained by". No table needed: operators work on
    # literals too, which is handy for checking a rule before writing a query.
    assert pg.rows("select '19 .. 20'::seg <@ '18 .. 30'::seg as inside", database=database) == [
        {'inside': True}]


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
