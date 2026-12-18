"""pgstattuple: measure live, dead and free space in a table.

Use it to decide whether a table needs a VACUUM or a rewrite. Dead tuples
and free space show bloat that planner statistics only estimate. The
function reads the whole relation, so run it on demand, not on a schedule
for large tables.
"""


def run(pg, database):
    pg.create_extension('pgstattuple', database=database)
    pg.psql("""
        create table orders (id int, status text);
        insert into orders select g, 'new' from generate_series(1, 500) g;
        delete from orders where id <= 200;
    """, database=database)

    before = pg.rows('select tuple_count, dead_tuple_count from pgstattuple(\'orders\')',
                     database=database)
    assert before[0]['tuple_count'] == 300
    assert before[0]['dead_tuple_count'] > 0

    pg.psql('vacuum orders', database=database)
    after = pg.rows('select tuple_count, dead_tuple_count from pgstattuple(\'orders\')',
                    database=database)
    assert after[0]['tuple_count'] == 300
    assert after[0]['dead_tuple_count'] == 0
    return [before[0], after[0]]
