"""tablefunc: crosstab and other table-returning helper functions.

Use it to pivot long-format rows into a wide report, such as one row per
region with a column per quarter, without writing a CASE expression for each
column. The output column list has to be declared by the caller, so keep it
in step with the source data.
"""


def run(pg, database):
    pg.create_extension('tablefunc', database=database)
    pg.psql("""
        create table sales (region text, quarter text, amount int);
        insert into sales values
            ('north', 'q1', 100), ('north', 'q2', 150),
            ('south', 'q1', 80),  ('south', 'q2', 90), ('south', 'q3', 60);
    """, database=database)

    # Missing cells come back as NULL, here north has no q3 sale.
    rows = pg.rows("""
        select * from crosstab(
            'select region, quarter, amount from sales order by 1, 2',
            'select distinct quarter from sales order by 1'
        ) as report(region text, q1 int, q2 int, q3 int)
        order by region
    """, database=database)
    assert rows == [
        {'region': 'north', 'q1': 100, 'q2': 150, 'q3': None},
        {'region': 'south', 'q1': 80, 'q2': 90, 'q3': 60},
    ]
    return rows
