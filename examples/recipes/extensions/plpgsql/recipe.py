"""plpgsql: procedural SQL with loops and exception handlers.

Shows a PL/pgSQL function with a loop and a per-item exception handler, the kind
of logic that is awkward as one SQL statement. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Ask for plpgsql. PostgreSQL installs it in every new database, so
    # this call does nothing. create_extension is idempotent by default, so it
    # is safe to call whether or not the language is already present.
    pg.create_extension('plpgsql', database=database)

    # Step 2. Define count_bad_divisors. It takes an array, divides 100 by each
    # element and counts the elements that cause a division by zero.
    #
    # The body is in $$ dollar quotes, which avoid escaping the single quotes
    # inside it. declare lists the variables: d holds one array element and bad
    # is the counter, starting at 0 (:= is assignment).
    #
    # foreach d in array divisors loop visits each element in turn.
    # The inner begin ... exception ... end block is a handler for one element.
    # perform runs a query and discards its result, which is how plpgsql calls
    # an expression for its side effect. Here the side effect is the error
    # raised by 100 / 0. When that error is division_by_zero, the handler runs
    # and bad goes up by one; the loop then continues with the next element.
    # Any other error still stops the function.
    #
    # A block with an exception handler runs inside a subtransaction, which costs
    # time. Wrapping every row of a large table this way is slow, so measure
    # before doing it.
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

    # Step 3. Call the function with [5, 0, 2, 0, 0]. Two of the five elements
    # are not zero and divide cleanly. The three zeros each raise an error that
    # the handler counts, so the result is 3.
    result = pg.rows('select count_bad_divisors(array[5, 0, 2, 0, 0]) as bad', database=database)
    assert result == [{'bad': 3}]
    return result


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
