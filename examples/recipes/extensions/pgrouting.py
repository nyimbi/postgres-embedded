"""pgrouting: shortest paths and routing on a graph stored in tables.

Use it for routing, delivery sequencing or any "cheapest way from A to B"
question over a network kept in PostgreSQL. The edge table is ordinary data,
so road closures or updated travel times are plain UPDATE statements.
"""


def run(pg, database):
    pg.create_extension('pgrouting', database=database, cascade=True)
    pg.psql("""
        create table edges (
            id int primary key, source int, target int,
            cost float8, reverse_cost float8
        );
        insert into edges values
            (1, 1, 2, 1, 1),
            (2, 2, 3, 2, 2),
            (3, 1, 3, 5, 5),
            (4, 3, 4, 1, -1);
    """, database=database)

    # 1 to 3 is cheapest through node 2 (cost 3), not the direct edge (cost 5).
    path = pg.rows("""
        select node, agg_cost from pgr_dijkstra(
            'select id, source, target, cost, reverse_cost from edges', 1, 3, true)
        order by seq
    """, database=database)
    assert [row['node'] for row in path] == [1, 2, 3]
    assert path[-1]['agg_cost'] == 3
    return path
