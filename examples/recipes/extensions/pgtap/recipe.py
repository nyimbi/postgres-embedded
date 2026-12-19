"""pgtap: unit tests for SQL, written in SQL and reported as TAP.

Runs assertions about functions, triggers and constraints inside the database,
and prints the results as TAP. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load pgTAP into the recipe's database. Its test functions, such as
    # ok() and is(), become available to SQL in that database.
    pg.create_extension('pgtap', database=database)

    # Step 2. Run the test script as one psql call. Each select that calls a test
    # function prints one TAP line. plan(3) comes first and declares how many
    # tests the script should run.
    #   ok(boolean, description)            passes when the expression is true
    #   is(got, want, description)          passes when got = want
    #   isnt(got, want, description)        passes when got <> want
    #   finish()                            prints a summary and closes the plan
    # tuples_only=True stops psql printing column headers and row counts, so the
    # returned text is plain TAP lines.
    tap = pg.psql("""
        select plan(3);
        select ok(1 + 1 = 2, 'addition works');
        select is(upper('abc'), 'ABC', 'upper() works');
        select isnt(1, 2, 'values differ');
        select finish();
    """, database=database, tuples_only=True)

    # Step 3. Check the TAP text. A failed test prints "not ok" in the output, so
    # the recipe checks the text itself. "1..3" is the plan line, and each passing
    # test prints "ok N - description".
    assert '1..3' in tap, tap
    assert 'ok 1 - addition works' in tap, tap
    assert 'not ok' not in tap, tap
    return tap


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
