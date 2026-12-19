"""tablefunc: crosstab and other table-returning helper functions.

Pivots long-format rows into a wide report, such as one row per region with a
column per quarter, without a CASE expression for each column. The walkthrough
is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into this recipe's own database.
    pg.create_extension('tablefunc', database=database)

    # Step 2. Long format: one row per region and quarter. crosstab needs this
    # shape, because it turns the quarter values into columns. North has no q3
    # sale, so that combination is absent from the data.
    pg.psql("""
        create table sales (region text, quarter text, amount int);
        insert into sales values
            ('north', 'q1', 100), ('north', 'q2', 150),
            ('south', 'q1', 80),  ('south', 'q2', 90), ('south', 'q3', 60);
    """, database=database)

    # Step 3. crosstab takes two SQL strings. The first returns (row name,
    # category, value) and must be ordered by row name, then category, or the
    # output rows are split. The second returns the category values, which
    # become the column headings in the order they arrive. The "as report(...)"
    # list names and types the output columns, because crosstab returns an
    # anonymous record. The outer order by region fixes the output order.
    rows = pg.rows("""
        select * from crosstab(
            'select region, quarter, amount from sales order by 1, 2',
            'select distinct quarter from sales order by 1'
        ) as report(region text, q1 int, q2 int, q3 int)
        order by region
    """, database=database)

    # Step 4. Missing cells come back as NULL, here north has no q3 sale.
    assert rows == [
        {'region': 'north', 'q1': 100, 'q2': 150, 'q3': None},
        {'region': 'south', 'q1': 80, 'q2': 90, 'q3': 60},
    ]
    return rows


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
