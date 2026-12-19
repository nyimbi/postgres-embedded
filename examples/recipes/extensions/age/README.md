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

It builds a company graph: five `Person` vertices (Ada, Grace, Linus,
Margaret, Barbara), three `Company` vertices, `KNOWS` edges carrying a
`since` year and `WORKS_AT` edges carrying a `role`. Then it queries it:

1. Creates the extension in the throwaway database and the graph `social`.
2. Populates the graph with one `CREATE` statement holding all the patterns.
3. Counts the `Person` vertices with `MATCH (p:Person) RETURN count(p)`.
4. Walks exactly two `KNOWS` hops from Ada, which returns Linus (Grace is one
   hop, so she is excluded).
5. Walks 1 to 3 hops, undirected and `DISTINCT`, which returns Ada's whole
   connected component: Grace and Linus.
6. Aggregates over edges: people per company.
7. Filters on a property, `WHERE p.born > 1950`.
8. Updates a property with `SET`, then removes a vertex with
   `DETACH DELETE` and confirms the count fell to four.

Each query goes through `_cypher()`, which wraps the openCypher in
`cypher('social', $cy$ ... $cy$)` and declares its output columns.

## Things to know

- Each `psql` call starts a new session, so every statement carries the
  `SESSION` preamble: `LOAD 'age'`, `search_path = ag_catalog`, and
  `\set QUIET on` to keep psql's command tags out of the output.
- `[:KNOWS*2]` means exactly two hops; `*1..3` is a range. An arrow means
  directed, no arrow means either direction.
- `DETACH DELETE` removes a vertex and its edges. Plain `DELETE` refuses while
  an edge still points at the vertex.
- Multi-column rows come back joined with `|` because psql runs unaligned.
- The recipe loads the library per session and has no `PRELOAD` entry.

## Run it

Standalone (it starts its own throwaway server), or through the harness:

```bash
python examples/recipes/extensions/age/recipe.py
pytest tests/test_extension_recipes.py -k age
```

## Further reading

[Apache AGE project](https://age.apache.org/)
<!-- --8<-- [end:body] -->
