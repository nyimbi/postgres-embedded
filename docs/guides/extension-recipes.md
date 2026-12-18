# Extension recipes

Every extension bundled in the wheel has a short, tested recipe: a real task
done with the extension, with assertions on the result. Each recipe is a directory in
[`examples/recipes/extensions/`](https://github.com/nyimbi/postgres-embedded/tree/main/examples/recipes/extensions)
holding a `README.md` that explains it and a `recipe.py` holding a `README.md` that explains it and a `recipe.py` with a `run(pg, database)` function. `tests/test_extension_recipes.py` runs all of them
and fails if a bundled extension has no recipe. The code below is included from those
files, so it is the code that the tests run.

Extensions that must be in `shared_preload_libraries` carry a `PRELOAD` list; pass it as
`get_server(preload=[...])`. A recipe that needs a server setting, such as `wal_level`, carries a `CONFIG` dict; pass it as
`get_server(config={...})`. A recipe that needs a server setting, such as `wal_level`, carries a `CONFIG` dict; pass it as
`get_server(config={...})`. To run one recipe:

```bash
pytest tests/test_extension_recipes.py -k pg_trgm
```



## Contents

- [`age`](#age): Apache AGE graph database queries (openCypher inside PostgreSQL).
- [`amcheck`](#amcheck): Verify that B-tree indexes are structurally sound.
- [`autoinc`](#autoinc): Fill an integer column from a sequence on insert.
- [`bloom`](#bloom): Signature index for equality filters across many columns.
- [`btree_gin`](#btree_gin): B-tree operator classes for GIN indexes.
- [`btree_gist`](#btree_gist): B-tree operator classes for GiST indexes.
- [`citext`](#citext): Case-insensitive text type.
- [`cube`](#cube): Multidimensional points and boxes.
- [`dblink`](#dblink): Run SQL on another PostgreSQL database from inside a query.
- [`dict_int`](#dict_int): Text search dictionary for integers.
- [`dict_xsyn`](#dict_xsyn): Text search dictionary for synonyms.
- [`earthdistance`](#earthdistance): Great-circle distance between points on Earth.
- [`file_fdw`](#file_fdw): Query a CSV file on the database server as a table.
- [`fuzzystrmatch`](#fuzzystrmatch): Edit distance and phonetic codes for strings.
- [`h3`](#h3): Uber's hexagonal hierarchical spatial index.
- [`hstore`](#hstore): Key/value pairs stored in a single column.
- [`hypopg`](#hypopg): Hypothetical indexes that only the planner sees.
- [`insert_username`](#insert_username): Record the inserting database user in a column.
- [`intagg`](#intagg): Integer aggregates and array enumeration (legacy helpers).
- [`intarray`](#intarray): Operators and GiST/GIN indexes for int4 arrays.
- [`ip4r`](#ip4r): IPv4 addresses and ranges with GiST indexing.
- [`isn`](#isn): Validated product numbers (ISBN, ISMN, ISSN, EAN13, UPC).
- [`lo`](#lo): Keep large objects in step with the rows that reference them.
- [`ltree`](#ltree): Hierarchical label paths.
- [`moddatetime`](#moddatetime): Stamp a column with the time of each update.
- [`pageinspect`](#pageinspect): Look inside table and index pages.
- [`pg_buffercache`](#pg_buffercache): See what is in PostgreSQL's shared buffer cache.
- [`pg_cron`](#pg_cron): Run SQL on a timetable, inside the server.
- [`pg_freespacemap`](#pg_freespacemap): Read the free space map for a table.
- [`pg_logicalinspect`](#pg_logicalinspect): Inspect the snapshot files behind logical decoding.
- [`pg_partman`](#pg_partman): Create and maintain time or id based partitions.
- [`pg_prewarm`](#pg_prewarm): Load a relation's pages into the buffer cache.
- [`pg_qualstats`](#pg_qualstats): Collect the WHERE-clause predicates that queries actually use.
- [`pg_stat_kcache`](#pg_stat_kcache): Operating system resource use per statement.
- [`pg_stat_statements`](#pg_stat_statements): Count calls and time spent per normalized query.
- [`pg_surgery`](#pg_surgery): Freeze or remove individual tuples in a damaged table.
- [`pg_trgm`](#pg_trgm): Fuzzy text search by trigram similarity.
- [`pg_uuidv7`](#pg_uuidv7): Time-ordered UUID version 7 generation.
- [`pg_visibility`](#pg_visibility): Inspect the visibility map of a table.
- [`pg_walinspect`](#pg_walinspect): Read write-ahead log records with SQL.
- [`pgrouting`](#pgrouting): Shortest paths and routing on a graph stored in tables.
- [`pgrowlocks`](#pgrowlocks): See which rows are locked and by which backends.
- [`pgstattuple`](#pgstattuple): Measure live, dead and free space in a table.
- [`pgtap`](#pgtap): Unit tests for SQL, written in SQL and reported as TAP.
- [`plpgsql`](#plpgsql): Procedural SQL with loops and exception handlers.
- [`postgis`](#postgis): Spatial types, distances and indexes.
- [`postgres_fdw`](#postgres_fdw): Query tables on another PostgreSQL server as if they were local.
- [`refint`](#refint): Referential integrity as trigger functions.
- [`rum`](#rum): Full-text search index that returns ranked results from the index.
- [`seg`](#seg): Line segments and ranges of floating-point numbers.
- [`semver`](#semver): Semantic version numbers with correct ordering.
- [`tablefunc`](#tablefunc): Crosstab and other table-returning helper functions.
- [`tcn`](#tcn): Send a NOTIFY whenever a row changes.
- [`tsm_system_rows`](#tsm_system_rows): TABLESAMPLE SYSTEM_ROWS for an exact-size random sample.
- [`tsm_system_time`](#tsm_system_time): TABLESAMPLE SYSTEM_TIME for a time-boxed sample.
- [`unaccent`](#unaccent): Remove diacritics from text.
- [`vector`](#vector): Vector similarity search with HNSW indexes (pgvector).

## age

--8<-- "examples/recipes/extensions/age/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/age/recipe.py):

```python
--8<-- "examples/recipes/extensions/age/recipe.py"
```

## amcheck

--8<-- "examples/recipes/extensions/amcheck/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/amcheck/recipe.py):

```python
--8<-- "examples/recipes/extensions/amcheck/recipe.py"
```

## autoinc

--8<-- "examples/recipes/extensions/autoinc/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/autoinc/recipe.py):

```python
--8<-- "examples/recipes/extensions/autoinc/recipe.py"
```

## bloom

--8<-- "examples/recipes/extensions/bloom/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/bloom/recipe.py):

```python
--8<-- "examples/recipes/extensions/bloom/recipe.py"
```

## btree_gin

--8<-- "examples/recipes/extensions/btree_gin/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/btree_gin/recipe.py):

```python
--8<-- "examples/recipes/extensions/btree_gin/recipe.py"
```

## btree_gist

--8<-- "examples/recipes/extensions/btree_gist/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/btree_gist/recipe.py):

```python
--8<-- "examples/recipes/extensions/btree_gist/recipe.py"
```

## citext

--8<-- "examples/recipes/extensions/citext/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/citext/recipe.py):

```python
--8<-- "examples/recipes/extensions/citext/recipe.py"
```

## cube

--8<-- "examples/recipes/extensions/cube/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/cube/recipe.py):

```python
--8<-- "examples/recipes/extensions/cube/recipe.py"
```

## dblink

--8<-- "examples/recipes/extensions/dblink/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/dblink/recipe.py):

```python
--8<-- "examples/recipes/extensions/dblink/recipe.py"
```

## dict_int

--8<-- "examples/recipes/extensions/dict_int/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/dict_int/recipe.py):

```python
--8<-- "examples/recipes/extensions/dict_int/recipe.py"
```

## dict_xsyn

--8<-- "examples/recipes/extensions/dict_xsyn/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/dict_xsyn/recipe.py):

```python
--8<-- "examples/recipes/extensions/dict_xsyn/recipe.py"
```

## earthdistance

--8<-- "examples/recipes/extensions/earthdistance/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/earthdistance/recipe.py):

```python
--8<-- "examples/recipes/extensions/earthdistance/recipe.py"
```

## file_fdw

--8<-- "examples/recipes/extensions/file_fdw/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/file_fdw/recipe.py):

```python
--8<-- "examples/recipes/extensions/file_fdw/recipe.py"
```

## fuzzystrmatch

--8<-- "examples/recipes/extensions/fuzzystrmatch/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/fuzzystrmatch/recipe.py):

```python
--8<-- "examples/recipes/extensions/fuzzystrmatch/recipe.py"
```

## h3

--8<-- "examples/recipes/extensions/h3/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/h3/recipe.py):

```python
--8<-- "examples/recipes/extensions/h3/recipe.py"
```

## hstore

--8<-- "examples/recipes/extensions/hstore/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/hstore/recipe.py):

```python
--8<-- "examples/recipes/extensions/hstore/recipe.py"
```

## hypopg

--8<-- "examples/recipes/extensions/hypopg/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/hypopg/recipe.py):

```python
--8<-- "examples/recipes/extensions/hypopg/recipe.py"
```

## insert_username

--8<-- "examples/recipes/extensions/insert_username/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/insert_username/recipe.py):

```python
--8<-- "examples/recipes/extensions/insert_username/recipe.py"
```

## intagg

--8<-- "examples/recipes/extensions/intagg/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/intagg/recipe.py):

```python
--8<-- "examples/recipes/extensions/intagg/recipe.py"
```

## intarray

--8<-- "examples/recipes/extensions/intarray/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/intarray/recipe.py):

```python
--8<-- "examples/recipes/extensions/intarray/recipe.py"
```

## ip4r

--8<-- "examples/recipes/extensions/ip4r/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/ip4r/recipe.py):

```python
--8<-- "examples/recipes/extensions/ip4r/recipe.py"
```

## isn

--8<-- "examples/recipes/extensions/isn/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/isn/recipe.py):

```python
--8<-- "examples/recipes/extensions/isn/recipe.py"
```

## lo

--8<-- "examples/recipes/extensions/lo/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/lo/recipe.py):

```python
--8<-- "examples/recipes/extensions/lo/recipe.py"
```

## ltree

--8<-- "examples/recipes/extensions/ltree/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/ltree/recipe.py):

```python
--8<-- "examples/recipes/extensions/ltree/recipe.py"
```

## moddatetime

--8<-- "examples/recipes/extensions/moddatetime/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/moddatetime/recipe.py):

```python
--8<-- "examples/recipes/extensions/moddatetime/recipe.py"
```

## pageinspect

--8<-- "examples/recipes/extensions/pageinspect/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/pageinspect/recipe.py):

```python
--8<-- "examples/recipes/extensions/pageinspect/recipe.py"
```

## pg_buffercache

--8<-- "examples/recipes/extensions/pg_buffercache/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/pg_buffercache/recipe.py):

```python
--8<-- "examples/recipes/extensions/pg_buffercache/recipe.py"
```

## pg_cron

--8<-- "examples/recipes/extensions/pg_cron/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/pg_cron/recipe.py):

```python
--8<-- "examples/recipes/extensions/pg_cron/recipe.py"
```

## pg_freespacemap

--8<-- "examples/recipes/extensions/pg_freespacemap/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/pg_freespacemap/recipe.py):

```python
--8<-- "examples/recipes/extensions/pg_freespacemap/recipe.py"
```

## pg_logicalinspect

--8<-- "examples/recipes/extensions/pg_logicalinspect/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/pg_logicalinspect/recipe.py):

```python
--8<-- "examples/recipes/extensions/pg_logicalinspect/recipe.py"
```

## pg_partman

--8<-- "examples/recipes/extensions/pg_partman/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/pg_partman/recipe.py):

```python
--8<-- "examples/recipes/extensions/pg_partman/recipe.py"
```

## pg_prewarm

--8<-- "examples/recipes/extensions/pg_prewarm/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/pg_prewarm/recipe.py):

```python
--8<-- "examples/recipes/extensions/pg_prewarm/recipe.py"
```

## pg_qualstats

--8<-- "examples/recipes/extensions/pg_qualstats/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/pg_qualstats/recipe.py):

```python
--8<-- "examples/recipes/extensions/pg_qualstats/recipe.py"
```

## pg_stat_kcache

--8<-- "examples/recipes/extensions/pg_stat_kcache/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/pg_stat_kcache/recipe.py):

```python
--8<-- "examples/recipes/extensions/pg_stat_kcache/recipe.py"
```

## pg_stat_statements

--8<-- "examples/recipes/extensions/pg_stat_statements/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/pg_stat_statements/recipe.py):

```python
--8<-- "examples/recipes/extensions/pg_stat_statements/recipe.py"
```

## pg_surgery

--8<-- "examples/recipes/extensions/pg_surgery/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/pg_surgery/recipe.py):

```python
--8<-- "examples/recipes/extensions/pg_surgery/recipe.py"
```

## pg_trgm

--8<-- "examples/recipes/extensions/pg_trgm/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/pg_trgm/recipe.py):

```python
--8<-- "examples/recipes/extensions/pg_trgm/recipe.py"
```

## pg_uuidv7

--8<-- "examples/recipes/extensions/pg_uuidv7/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/pg_uuidv7/recipe.py):

```python
--8<-- "examples/recipes/extensions/pg_uuidv7/recipe.py"
```

## pg_visibility

--8<-- "examples/recipes/extensions/pg_visibility/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/pg_visibility/recipe.py):

```python
--8<-- "examples/recipes/extensions/pg_visibility/recipe.py"
```

## pg_walinspect

--8<-- "examples/recipes/extensions/pg_walinspect/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/pg_walinspect/recipe.py):

```python
--8<-- "examples/recipes/extensions/pg_walinspect/recipe.py"
```

## pgrouting

--8<-- "examples/recipes/extensions/pgrouting/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/pgrouting/recipe.py):

```python
--8<-- "examples/recipes/extensions/pgrouting/recipe.py"
```

## pgrowlocks

--8<-- "examples/recipes/extensions/pgrowlocks/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/pgrowlocks/recipe.py):

```python
--8<-- "examples/recipes/extensions/pgrowlocks/recipe.py"
```

## pgstattuple

--8<-- "examples/recipes/extensions/pgstattuple/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/pgstattuple/recipe.py):

```python
--8<-- "examples/recipes/extensions/pgstattuple/recipe.py"
```

## pgtap

--8<-- "examples/recipes/extensions/pgtap/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/pgtap/recipe.py):

```python
--8<-- "examples/recipes/extensions/pgtap/recipe.py"
```

## plpgsql

--8<-- "examples/recipes/extensions/plpgsql/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/plpgsql/recipe.py):

```python
--8<-- "examples/recipes/extensions/plpgsql/recipe.py"
```

## postgis

--8<-- "examples/recipes/extensions/postgis/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/postgis/recipe.py):

```python
--8<-- "examples/recipes/extensions/postgis/recipe.py"
```

## postgres_fdw

--8<-- "examples/recipes/extensions/postgres_fdw/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/postgres_fdw/recipe.py):

```python
--8<-- "examples/recipes/extensions/postgres_fdw/recipe.py"
```

## refint

--8<-- "examples/recipes/extensions/refint/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/refint/recipe.py):

```python
--8<-- "examples/recipes/extensions/refint/recipe.py"
```

## rum

--8<-- "examples/recipes/extensions/rum/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/rum/recipe.py):

```python
--8<-- "examples/recipes/extensions/rum/recipe.py"
```

## seg

--8<-- "examples/recipes/extensions/seg/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/seg/recipe.py):

```python
--8<-- "examples/recipes/extensions/seg/recipe.py"
```

## semver

--8<-- "examples/recipes/extensions/semver/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/semver/recipe.py):

```python
--8<-- "examples/recipes/extensions/semver/recipe.py"
```

## tablefunc

--8<-- "examples/recipes/extensions/tablefunc/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/tablefunc/recipe.py):

```python
--8<-- "examples/recipes/extensions/tablefunc/recipe.py"
```

## tcn

--8<-- "examples/recipes/extensions/tcn/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/tcn/recipe.py):

```python
--8<-- "examples/recipes/extensions/tcn/recipe.py"
```

## tsm_system_rows

--8<-- "examples/recipes/extensions/tsm_system_rows/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/tsm_system_rows/recipe.py):

```python
--8<-- "examples/recipes/extensions/tsm_system_rows/recipe.py"
```

## tsm_system_time

--8<-- "examples/recipes/extensions/tsm_system_time/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/tsm_system_time/recipe.py):

```python
--8<-- "examples/recipes/extensions/tsm_system_time/recipe.py"
```

## unaccent

--8<-- "examples/recipes/extensions/unaccent/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/unaccent/recipe.py):

```python
--8<-- "examples/recipes/extensions/unaccent/recipe.py"
```

## vector

--8<-- "examples/recipes/extensions/vector/README.md:body"

The code, from [`recipe.py`](https://github.com/nyimbi/postgres-embedded/blob/main/examples/recipes/extensions/vector/recipe.py):

```python
--8<-- "examples/recipes/extensions/vector/recipe.py"
```
