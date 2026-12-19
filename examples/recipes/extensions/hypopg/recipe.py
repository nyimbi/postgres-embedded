"""hypopg: hypothetical indexes that only the planner sees.

Answers "would this index help?" before paying for a build on a large table.
EXPLAIN (without ANALYZE) considers hypothetical indexes, and nothing is
written to disk. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension, which provides the hypopg_* functions.
    pg.create_extension('hypopg', database=database)

    # Step 2. A table of 200,000 readings across 1,000 sensors. ANALYZE gathers
    # the row counts and value distribution that the planner needs to estimate
    # how many rows a filter returns. Without it, the plan rests on default guesses.
    pg.psql("""
        create table readings (sensor_id int, value float8);
        insert into readings select g % 1000, g * 0.5 from generate_series(1, 200000) g;
        analyze readings;
    """, database=database)

    # Step 3. Hypothetical indexes exist only in the session that creates them,
    # so the create, explain and reset calls all run in this one psql session.
    # hypopg_create_index takes a CREATE INDEX statement as text, registers the
    # index without building it, and returns its name. The name carries an OID
    # tag, such as <13139>btree_readings_sensor_id. EXPLAIN without ANALYZE
    # shows the plan the planner would choose if the index existed. hypopg_reset
    # drops every hypothetical index in the session. hypopg_list_indexes is a
    # view of the indexes that still exist. tuples_only prints the rows without
    # headers, so the output lines are the values alone.
    out = pg.psql("""
        select indexname from hypopg_create_index('create index on readings (sensor_id)');
        explain select value from readings where sensor_id = 42;
        select hypopg_reset();
        select count(*) from hypopg_list_indexes;
    """, database=database, tuples_only=True).splitlines()

    # Step 4. The output is line based: the first line is the index name, the
    # last line is the count, and the lines between are the plan. The index name
    # appears in the plan only if the planner chose to use the hypothetical index,
    # so the first assert shows the index was considered and used. The second
    # assert checks that the reset left no hypothetical indexes behind.
    name, plan, left = out[0].strip(), out[1:-1], out[-1].strip()
    assert any(name in line for line in plan), plan
    assert left == '0', left
    return plan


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
