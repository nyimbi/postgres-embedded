# pgrouting

<!-- --8<-- [start:body] -->
Shortest paths and routing on a graph stored in tables.

## What it is

`pgrouting` adds graph algorithms to PostgreSQL. You store a network as rows in a
table: each row is an edge with a source node, a target node, a cost for travelling
forward and a cost for travelling in reverse. The functions read that table as
plain SQL and return the route, step by step.

## When to use it

Use it for routing, delivery sequencing, or any "cheapest way from A to B" question
over a network that already lives in PostgreSQL. The network is ordinary data, so a
road closure or a new travel time is an `UPDATE` on the edge table, and the next
route query sees it.

## What the recipe does

1. Creates the extension with `cascade=True`, which also installs the extensions
   pgRouting depends on. Here those are `postgis` and `plpgsql`.
2. Creates an `edges` table with four directed edges and inserts them. Edge 3 is a
   direct road from node 1 to node 3 that costs 5. Edges 1 and 2 reach node 3 by
   way of node 2 for a total of 3.
3. Calls `pgr_dijkstra`, which runs Dijkstra's algorithm. It takes a SQL string that
   selects the edge columns, the start node (1), the end node (3) and a `directed`
   flag. Each output row is one step of the route, with `seq` giving the order and
   `agg_cost` the running total cost.
4. Asserts that the route visits nodes 1, 2, 3 in that order and that the total
   cost is 3. The direct edge would cost 5, so the route through node 2 wins.

## Things to know

- With `directed` set to `true`, `cost` is used going from source to target and
  `reverse_cost` going from target to source. A `reverse_cost` of `-1` blocks travel
  in that direction. Edge 4 is one-way for this reason.
- The edge query is passed as a string, so the column names it selects must match
  what pgRouting expects: `id`, `source`, `target`, `cost` and `reverse_cost`.
- `agg_cost` on the last step is the total cost of the route.

## Run it

```bash
pytest tests/test_extension_recipes.py -k pgrouting
```

## Further reading

[pgRouting project](https://pgrouting.org/)
<!-- --8<-- [end:body] -->
