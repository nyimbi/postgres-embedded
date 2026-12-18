"""pgtap: unit tests for SQL, written in SQL and reported as TAP.

Use it to test functions, triggers and constraints in the database itself, so
the same checks run in CI and against a migration in staging. The output is TAP,
which any test harness can read.
"""


def run(pg, database):
    pg.create_extension('pgtap', database=database)
    tap = pg.psql("""
        select plan(3);
        select ok(1 + 1 = 2, 'addition works');
        select is(upper('abc'), 'ABC', 'upper() works');
        select isnt(1, 2, 'values differ');
        select finish();
    """, database=database, tuples_only=True)
    assert '1..3' in tap, tap
    assert 'ok 1 - addition works' in tap, tap
    assert 'not ok' not in tap, tap
    return tap
