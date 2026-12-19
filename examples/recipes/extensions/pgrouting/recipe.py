"""pgrouting: shortest paths and routing on a graph stored in tables.

Finds the cheapest route between two nodes of a network kept in ordinary tables.
The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load pgRouting into the recipe's database. cascade=True also installs
    # the extensions it depends on, which here are postgis and plpgsql.
    pg.create_extension('pgrouting', database=database, cascade=True)

    # Step 2. A small directed graph. Each row is one edge from source to target.
    # cost is the price of travelling source to target. reverse_cost is the price
    # of travelling target to source; -1 means that direction is not allowed.
    # Edge 3 is a direct road from 1 to 3 that costs more than going through 2.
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

    # Step 3. pgr_dijkstra(edges_sql, start, end, directed) runs Dijkstra's
    # algorithm. The first argument is a SQL string that returns the edge columns
    # pgRouting needs (id, source, target, cost, reverse_cost). 1 is the start
    # node, 3 the end node, and true makes the graph directed, so the cost and
    # reverse_cost columns decide which way each edge may be used.
    #
    # Each output row is one step of the route: seq orders the steps, node is the
    # node reached, and agg_cost is the total cost from the start up to that node.
    # order by seq returns the steps in travel order.
    path = pg.rows("""
        select node, agg_cost from pgr_dijkstra(
            'select id, source, target, cost, reverse_cost from edges', 1, 3, true)
        order by seq
    """, database=database)

    # Step 4. The route 1, 2, 3 costs 1 + 2 = 3. The direct edge 1 to 3 costs 5,
    # so the cheapest route goes through node 2. agg_cost on the last step is the
    # total cost of the route.
    assert [row['node'] for row in path] == [1, 2, 3]
    assert path[-1]['agg_cost'] == 3
    return path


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
