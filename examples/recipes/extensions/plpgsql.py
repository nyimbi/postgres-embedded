"""plpgsql: procedural SQL with loops and exception handlers.

plpgsql is installed in every new database, so this recipe only shows the
language at work. Use it for logic that is awkward as one SQL statement:
row-by-row checks, batching, or a step that may fail and should be counted
rather than abort the whole call.
"""


def run(pg, database):
    pg.create_extension('plpgsql', database=database)
    pg.psql("""
        create function count_bad_divisors(divisors int[]) returns int
        language plpgsql as $$
        declare
            d int;
            bad int := 0;
        begin
            foreach d in array divisors loop
                begin
                    perform 100 / d;
                exception when division_by_zero then
                    bad := bad + 1;
                end;
            end loop;
            return bad;
        end;
        $$;
    """, database=database)

    result = pg.rows('select count_bad_divisors(array[5, 0, 2, 0, 0]) as bad', database=database)
    assert result == [{'bad': 3}]
    return result
