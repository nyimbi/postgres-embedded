"""intagg: integer aggregates and array enumeration (legacy helpers).

Use it only to keep older schemas and queries working: int_array_aggregate
collects an int4 column into an array per group, and int_array_enum turns
an array back into a set of rows. New code should call array_agg and unnest,
which are built in and cover the same ground.
"""


def run(pg, database):
    pg.create_extension('intagg', database=database)
    pg.psql("""
        create table visits (page text, user_id int);
        insert into visits values ('home', 1), ('home', 2), ('home', 1), ('docs', 3);
    """, database=database)

    rows = pg.rows("""
        select page, int_array_aggregate(user_id) as users
        from visits group by page order by page
    """, database=database)
    by_page = {row['page']: sorted(row['users']) for row in rows}
    assert by_page == {'docs': [3], 'home': [1, 1, 2]}

    enumerated = pg.rows("select int_array_enum('{7,8,9}'::int4[]) as v order by v",
                         database=database)
    assert [row['v'] for row in enumerated] == [7, 8, 9]
    return by_page
