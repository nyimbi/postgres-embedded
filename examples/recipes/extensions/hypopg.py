"""hypopg: hypothetical indexes that only the planner sees.

Use it to answer "would this index help?" before paying for a build on a big
table. EXPLAIN (without ANALYZE) considers hypothetical indexes, and nothing is
written to disk.
"""


def run(pg, database):
    pg.create_extension('hypopg', database=database)
    pg.psql("""
        create table readings (sensor_id int, value float8);
        insert into readings select g % 1000, g * 0.5 from generate_series(1, 200000) g;
        analyze readings;
    """, database=database)

    # Hypothetical indexes live in one session, so create and explain run in one psql call.
    out = pg.psql("""
        select indexname from hypopg_create_index('create index on readings (sensor_id)');
        explain select value from readings where sensor_id = 42;
        select hypopg_reset();
        select count(*) from hypopg_list_indexes;
    """, database=database, tuples_only=True).splitlines()
    name, plan, left = out[0].strip(), out[1:-1], out[-1].strip()
    assert any(name in line for line in plan), plan
    assert left == '0', left
    return plan
