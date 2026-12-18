# age

<!-- --8<-- [start:body] -->
Apache AGE graph database queries (openCypher inside PostgreSQL).

## What it is

`age` (Apache AGE) adds graph storage and querying to PostgreSQL. A graph is a
set of nodes joined by edges. AGE keeps each graph beside the ordinary tables
in the same database. Queries are written in openCypher, the open form of the
Cypher language, and run through the function `cypher()`. Results come back as
`agtype`, the extension's own value type, which holds JSON-like values.

## When to use it

Use it when the data is a graph, such as people, accounts or devices linked to
one another, and the questions are about paths between nodes: "who knows whom
two hops away". The same database can hold relational tables next to the graph.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates a graph called `social` and adds three `Person` nodes linked by two
   `KNOWS` edges: Ada knows Grace, and Grace knows Linus. The `CREATE` returns
   no rows.
3. Runs a two-hop query that starts at Ada. It casts each name to `text`, so
   psql prints plain strings.
4. Drops the `LOAD` and `SET` lines that psql prints for the preamble, then
   asserts that the only result is `Linus`.

## Things to know

- Each `psql` call starts a new session, so every statement carries the
  `SESSION` preamble. `LOAD 'age'` loads the library, and `search_path` makes
  `cypher()` and `create_graph()` resolve.
- `[:KNOWS*2]` means exactly two hops. Grace, one hop from Ada, is not in the
  result. A pattern such as `*1..2` would include her.
- The preamble runs in the same psql call as the query, so psql prints `LOAD`
  and `SET` before the values. The recipe removes them.
- The recipe loads the library per session and has no `PRELOAD` entry, so it
  needs no change to `shared_preload_libraries`.

## Run it

```bash
pytest tests/test_extension_recipes.py -k age
```

## Further reading

[Apache AGE project](https://age.apache.org/)
<!-- --8<-- [end:body] -->
