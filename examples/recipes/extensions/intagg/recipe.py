"""intagg: integer aggregates and array enumeration (legacy helpers).

Keeps older schemas and queries working. New code should call array_agg and
unnest, which are built in. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension, which provides int_array_aggregate and int_array_enum.
    pg.create_extension('intagg', database=database)

    # Step 2. Four visits. Two visits to home come from user 1, so the user id
    # appears twice in the home group.
    pg.psql("""
        create table visits (page text, user_id int);
        insert into visits values ('home', 1), ('home', 2), ('home', 1), ('docs', 3);
    """, database=database)

    # Step 3. int_array_aggregate is an aggregate: it collects the int4 values in
    # each group into one array. Like array_agg, it keeps duplicates, so user 1
    # appears twice for home. The order of elements inside an aggregate is not
    # guaranteed without an ORDER BY, so the recipe sorts each array in Python.
    rows = pg.rows("""
        select page, int_array_aggregate(user_id) as users
        from visits group by page order by page
    """, database=database)
    by_page = {row['page']: sorted(row['users']) for row in rows}
    assert by_page == {'docs': [3], 'home': [1, 1, 2]}

    # Step 4. int_array_enum takes an int4 array and returns its elements as
    # rows, the reverse of the aggregate. '{7,8,9}'::int4[] is an array literal,
    # cast to the array type the function expects. order by v sorts the rows,
    # since a set-returning function does not promise an order.
    enumerated = pg.rows("select int_array_enum('{7,8,9}'::int4[]) as v order by v",
                         database=database)
    assert [row['v'] for row in enumerated] == [7, 8, 9]
    return by_page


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
