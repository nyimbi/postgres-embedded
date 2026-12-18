# Extension recipes

Every extension bundled in the wheel has a short, tested recipe: a real task
done with the extension, with assertions on the result. Each recipe is a file in
[`examples/recipes/extensions/`](https://github.com/nyimbi/postgres-embedded/tree/main/examples/recipes/extensions)
with a `run(pg, database)` function. `tests/test_extension_recipes.py` runs all of them
and fails if a bundled extension has no recipe. The code below is included from those
files, so it is the code that the tests run.

Extensions that must be in `shared_preload_libraries` carry a `PRELOAD` list; pass it as
`get_server(preload=[...])`. To run one recipe:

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

Apache AGE graph database queries (openCypher inside PostgreSQL).

Use it when the data is a graph of people, accounts or devices and the
questions are about paths between nodes, such as "who knows whom two hops
away". Graphs live beside relational tables and are queried with cypher().

```python
--8<-- "examples/recipes/extensions/age.py"
```

## amcheck

Verify that B-tree indexes are structurally sound.

Use it after a crash, a storage fault, or when an index returns wrong rows,
and from a scheduled job on indexes that matter. bt_index_check reads the
index pages and raises an error on the first inconsistency it finds.

```python
--8<-- "examples/recipes/extensions/amcheck.py"
```

## autoinc

Fill an integer column from a sequence on insert.

Use it on tables that need a sequence-backed key but must keep the column a
plain integer, for example when an older schema or import tool expects that
layout. For new tables, a serial or identity column is the simpler choice.

```python
--8<-- "examples/recipes/extensions/autoinc.py"
```

## bloom

Signature index for equality filters across many columns.

Use it on wide tables that are filtered by any combination of equality
tests on several columns, where one B-tree per column would cost too much
space. A bloom index is lossy: it returns candidate rows and PostgreSQL
rechecks them against the heap, so results stay exact.

```python
--8<-- "examples/recipes/extensions/bloom.py"
```

## btree_gin

B-tree operator classes for GIN indexes.

Use it when one GIN index has to cover a scalar column next to an array or
jsonb column, for example a category and a tag list filtered together. GIN
cannot index plain scalars on its own, so btree_gin supplies them.

```python
--8<-- "examples/recipes/extensions/btree_gin.py"
```

## btree_gist

B-tree operator classes for GiST indexes.

Use it to put an exclusion constraint on a scheduling column next to an
equality column, such as no two bookings for the same room at the same
time. The constraint lives in the database, so no application code can
race past it.

```python
--8<-- "examples/recipes/extensions/btree_gist.py"
```

## citext

Case-insensitive text type.

Use it for email addresses and usernames that must be unique regardless of
case, so equality, primary keys and unique constraints ignore case without
lower() calls in every query.

```python
--8<-- "examples/recipes/extensions/citext.py"
```

## cube

Multidimensional points and boxes.

Use it for vector-like data with a few dimensions, such as colours or feature
scores, when you need Euclidean distance (<->) with a GiST index for
nearest-neighbour ordering.

```python
--8<-- "examples/recipes/extensions/cube.py"
```

## dblink

Run SQL on another PostgreSQL database from inside a query.

Use it for one-off cross-database reads and writes in a migration or a reporting
job, where a foreign data wrapper is more setup than the task needs. Each call
opens its own connection, so keep calls out of hot paths.

```python
--8<-- "examples/recipes/extensions/dblink.py"
```

## dict_int

Text search dictionary for integers.

Use it to cap how much of a very long digit string (an account or serial
number) is indexed, or to drop the sign so that -42 and 42 are one token.

```python
--8<-- "examples/recipes/extensions/dict_int.py"
```

## dict_xsyn

Text search dictionary for synonyms.

Use it so that a search for one word also finds documents that use its
abbreviations or alternative names, driven by a plain rules file that you can
edit without touching the schema.

```python
--8<-- "examples/recipes/extensions/dict_xsyn.py"
```

## earthdistance

Great-circle distance between points on Earth.

Use it for "stores within 10 km" or "nearest branch" queries on latitude and
longitude. It returns metres and can use a GiST index through earth_box().
Depends on cube, so it is installed with cascade.

```python
--8<-- "examples/recipes/extensions/earthdistance.py"
```

## file_fdw

Query a CSV file on the database server as a table.

Use it for a periodic export, such as a bank statement or a vendor feed, when
a COPY step is not wanted: the file stays where it is and every query reads it
fresh. The path must be absolute and readable by the server process. Creating
the foreign table needs superuser or the pg_read_server_files role.

```python
--8<-- "examples/recipes/extensions/file_fdw.py"
```

## fuzzystrmatch

Edit distance and phonetic codes for strings.

Use it to match names that are spelled differently or sound alike, such as
deduplicating customer records or offering "did you mean" suggestions ranked
by levenshtein() distance.

```python
--8<-- "examples/recipes/extensions/fuzzystrmatch.py"
```

## h3

Uber's hexagonal hierarchical spatial index.

Use it to bucket points into hexagonal cells at a chosen resolution, for
grouping, heatmaps or "everything within k rings of here" queries. Cells are
plain integers, so they index and join like any other key.

```python
--8<-- "examples/recipes/extensions/h3.py"
```

## hstore

Key/value pairs stored in a single column.

Use it for sparse attributes that vary per row (product options, import
metadata) when a full table per attribute set is overkill. A GIN index serves
key-existence and containment queries.

```python
--8<-- "examples/recipes/extensions/hstore.py"
```

## hypopg

Hypothetical indexes that only the planner sees.

Use it to answer "would this index help?" before paying for a build on a big
table. EXPLAIN (without ANALYZE) considers hypothetical indexes, and nothing is
written to disk.

```python
--8<-- "examples/recipes/extensions/hypopg.py"
```

## insert_username

Record the inserting database user in a column.

Use it for audit columns such as ``created_by`` on tables that several
application roles write to. The row records who inserted it, and the
application does not have to pass the user along.

```python
--8<-- "examples/recipes/extensions/insert_username.py"
```

## intagg

Integer aggregates and array enumeration (legacy helpers).

Use it only to keep older schemas and queries working: int_array_aggregate
collects an int4 column into an array per group, and int_array_enum turns
an array back into a set of rows. New code should call array_agg and unnest,
which are built in and cover the same ground.

```python
--8<-- "examples/recipes/extensions/intagg.py"
```

## intarray

Operators and GiST/GIN indexes for int4 arrays.

Use it for tag or category id lists stored as integer arrays, where you need
set queries such as "has tag 1 and 2 but not 3" (query_int syntax) and fast
containment without a join table. Null elements are rejected, so the array
stays a clean set of ids.

```python
--8<-- "examples/recipes/extensions/intarray.py"
```

## ip4r

IPv4 addresses and ranges with GiST indexing.

Use it for IP allow-lists, geo-IP blocks and network ownership tables, where a
row holds a CIDR block and you ask which blocks contain a given address.

```python
--8<-- "examples/recipes/extensions/ip4r.py"
```

## isn

Validated product numbers (ISBN, ISMN, ISSN, EAN13, UPC).

Use it to store book, journal and retail codes with check-digit validation
enforced by the column type, and to compare ISBN-10 and ISBN-13 forms of the
same book.

```python
--8<-- "examples/recipes/extensions/isn.py"
```

## lo

Keep large objects in step with the rows that reference them.

Use it with a column of type lo (a domain over oid) and the lo_manage
trigger. When the row is updated or deleted, the trigger unlinks the large
object it no longer references. Without it, a deleted row leaves an orphaned
object behind in pg_largeobject_metadata.

```python
--8<-- "examples/recipes/extensions/lo.py"
```

## ltree

Hierarchical label paths.

Use it for category trees, organisation charts or folder paths when you need
subtree queries (descendants, ancestors) with a GiST index instead of recursive
common table expressions.

```python
--8<-- "examples/recipes/extensions/ltree.py"
```

## moddatetime

Stamp a column with the time of each update.

Use it for ``updated_at`` columns. The trigger writes the current timestamp
into the named column on every UPDATE, so the application never has to
remember to set it.

```python
--8<-- "examples/recipes/extensions/moddatetime.py"
```

## pageinspect

Look inside table and index pages.

Use it to see how PostgreSQL lays data out on disk: page headers, line
pointers, tuple headers and free space. It is a debugging tool for storage
questions, not for application queries. It reads raw pages, so it needs a
superuser or an explicit grant.

```python
--8<-- "examples/recipes/extensions/pageinspect.py"
```

## pg_buffercache

See what is in PostgreSQL's shared buffer cache.

Use it to check whether a hot table is resident in shared_buffers, how much
of it is dirty, or how the cache compares with the working set. The view
scans the whole buffer pool, so query it on demand rather than from a hot
path.

```python
--8<-- "examples/recipes/extensions/pg_buffercache.py"
```

## pg_cron

Run SQL on a timetable, inside the server.

Use it for housekeeping that must happen on schedule without an external
cron host: nightly vacuum, partition maintenance, a materialized view refresh.
Its scheduler lives in one database (cron.database_name, 'postgres' by default),
so the extension is created there and jobs for other databases are created with
cron.schedule_in_database.

The job below is scheduled for 1 January only, and is removed again before the
recipe returns. The shared server keeps no schedule from this recipe.

Needs `preload=['pg_cron']`.

```python
--8<-- "examples/recipes/extensions/pg_cron.py"
```

## pg_freespacemap

Read the free space map for a table.

Use it to see how much room each heap page has left for new rows, which is
what the insert path uses to pick a target page. The map is maintained by
VACUUM, so it reflects the table as of the last vacuum.

```python
--8<-- "examples/recipes/extensions/pg_freespacemap.py"
```

## pg_logicalinspect

Inspect the snapshot files behind logical decoding.

Use it when a logical replication slot stalls and you need the snapshot state
the decoder rebuilt from disk. The snapshot files exist only when wal_level is
logical, which is not the default (replica). This recipe asserts the functions
are installed. It reads a real snapshot file only when the server was started
with get_server(config={'wal_level': 'logical'}); the shared test server keeps
the default, so the recipe returns after the function check there.

```python
--8<-- "examples/recipes/extensions/pg_logicalinspect.py"
```

## pg_partman

Create and maintain time or id based partitions.

Use it to turn a large append-only table into child tables that are created
ahead of time, so inserts never hit a missing partition. Retention and premaking
run from partman.run_maintenance(), usually scheduled with pg_cron.

```python
--8<-- "examples/recipes/extensions/pg_partman.py"
```

## pg_prewarm

Load a relation's pages into the buffer cache.

Use it after a restart to warm a hot table and its indexes before traffic
arrives, so the first requests do not pay for cold reads from disk.

```python
--8<-- "examples/recipes/extensions/pg_prewarm.py"
```

## pg_qualstats

Collect the WHERE-clause predicates that queries actually use.

Use it to decide which columns deserve an index: each row names a relation and
column a predicate filtered on, the operator, and how often it ran. Point it at
a staging copy of real traffic, then build the indexes the counts justify.

Needs `preload=['pg_qualstats']`.

```python
--8<-- "examples/recipes/extensions/pg_qualstats.py"
```

## pg_stat_kcache

Operating system resource use per statement.

It sits on top of pg_stat_statements and adds the CPU time and the physical
reads and writes the kernel saw for each statement. Use it to tell CPU-bound
queries from I/O-bound ones: high user time points at the plan or the amount of
data scanned, high reads point at cache misses.

Needs `preload=['pg_stat_statements', 'pg_stat_kcache']`.

```python
--8<-- "examples/recipes/extensions/pg_stat_kcache.py"
```

## pg_stat_statements

Count calls and time spent per normalized query.

Use it to find which statements dominate a workload: sort by total time to
find the expensive ones, or by calls to find chatty code paths. Constants are
replaced by parameters, so one query shape is one row.

Needs `preload=['pg_stat_statements']`.

```python
--8<-- "examples/recipes/extensions/pg_stat_statements.py"
```

## pg_surgery

Freeze or remove individual tuples in a damaged table.

Use it as a last resort when VACUUM stops on a corrupt heap page and no backup
holds the rows. heap_force_kill discards a tuple without checking its contents,
so run it against a copy of the table, never against the only copy.

```python
--8<-- "examples/recipes/extensions/pg_surgery.py"
```

## pg_trgm

Fuzzy text search by trigram similarity.

Use it for "did you mean" lookups, typo-tolerant search boxes and fast
``ILIKE '%term%'`` queries: a GIN trigram index serves both the similarity
operator ``%`` and unanchored ``LIKE``/``ILIKE`` patterns.

```python
--8<-- "examples/recipes/extensions/pg_trgm.py"
```

## pg_uuidv7

Time-ordered UUID version 7 generation.

Use it for primary keys that stay roughly in creation order, so B-tree
inserts append at the right edge instead of scattering across the index, and
the creation time can be read back from the key without a timestamp column.

```python
--8<-- "examples/recipes/extensions/pg_uuidv7.py"
```

## pg_visibility

Inspect the visibility map of a table.

Use it to confirm that VACUUM has marked pages all-visible and all-frozen,
which is what lets index-only scans skip heap fetches. It is a diagnostic:
a page that is not all-visible is not a fault, it just needs a vacuum.

```python
--8<-- "examples/recipes/extensions/pg_visibility.py"
```

## pg_walinspect

Read write-ahead log records with SQL.

Use it to see which WAL records a statement produced, to size the WAL a batch
job writes, or to debug replication without shell access to pg_waldump.

```python
--8<-- "examples/recipes/extensions/pg_walinspect.py"
```

## pgrouting

Shortest paths and routing on a graph stored in tables.

Use it for routing, delivery sequencing or any "cheapest way from A to B"
question over a network kept in PostgreSQL. The edge table is ordinary data,
so road closures or updated travel times are plain UPDATE statements.

```python
--8<-- "examples/recipes/extensions/pgrouting.py"
```

## pgrowlocks

See which rows are locked and by which backends.

Use it when a query is stuck behind a row lock and you need to know which
rows are locked, in what mode, and by which process. It scans the heap, so
it is a diagnostic to run on demand, not something to poll on a large table.

```python
--8<-- "examples/recipes/extensions/pgrowlocks.py"
```

## pgstattuple

Measure live, dead and free space in a table.

Use it to decide whether a table needs a VACUUM or a rewrite. Dead tuples
and free space show bloat that planner statistics only estimate. The
function reads the whole relation, so run it on demand, not on a schedule
for large tables.

```python
--8<-- "examples/recipes/extensions/pgstattuple.py"
```

## pgtap

Unit tests for SQL, written in SQL and reported as TAP.

Use it to test functions, triggers and constraints in the database itself, so
the same checks run in CI and against a migration in staging. The output is TAP,
which any test harness can read.

```python
--8<-- "examples/recipes/extensions/pgtap.py"
```

## plpgsql

Procedural SQL with loops and exception handlers.

plpgsql is installed in every new database, so this recipe only shows the
language at work. Use it for logic that is awkward as one SQL statement:
row-by-row checks, batching, or a step that may fail and should be counted
rather than abort the whole call.

```python
--8<-- "examples/recipes/extensions/plpgsql.py"
```

## postgis

Spatial types, distances and indexes.

Use it when the application stores coordinates and must answer questions
such as "how far apart" or "what is within 5 km". The geography type works
in metres on the spheroid, so distances are right without choosing a local
projection.

```python
--8<-- "examples/recipes/extensions/postgis.py"
```

## postgres_fdw

Query tables on another PostgreSQL server as if they were local.

Use it when a reporting schema needs live access to tables in another
database, such as an operational database or a sibling service. WHERE clauses
and aggregates are pushed to the remote server, so only the result crosses the
network.

```python
--8<-- "examples/recipes/extensions/postgres_fdw.py"
```

## refint

Referential integrity as trigger functions.

check_primary_key and check_foreign_key are the trigger-based form of a
foreign key. Use them only where a schema already depends on them, such as a
migration from an old trigger-based design. New schemas should use foreign
key constraints, which are faster and visible to the planner.

```python
--8<-- "examples/recipes/extensions/refint.py"
```

## rum

Full-text search index that returns ranked results from the index.

Use it when full-text search must order matches by position or proximity
(``<=>`` distance) without a sort step, for example phrase-like ranking of
short documents. It needs the rum extension, which is not part of contrib.

```python
--8<-- "examples/recipes/extensions/rum.py"
```

## seg

Line segments and ranges of floating-point numbers.

Use it for measurement ranges such as temperature bands or price ranges, where
you need containment and overlap tests with the usual range operators and a
GiST index.

```python
--8<-- "examples/recipes/extensions/seg.py"
```

## semver

Semantic version numbers with correct ordering.

Use it for package, release and migration versions, so that ORDER BY and
comparisons follow the semver precedence rules (1.10.0 is newer than 1.9.0)
instead of text order.

```python
--8<-- "examples/recipes/extensions/semver.py"
```

## tablefunc

Crosstab and other table-returning helper functions.

Use it to pivot long-format rows into a wide report, such as one row per
region with a column per quarter, without writing a CASE expression for each
column. The output column list has to be declared by the caller, so keep it
in step with the source data.

```python
--8<-- "examples/recipes/extensions/tablefunc.py"
```

## tcn

Send a NOTIFY whenever a row changes.

Use it to push row-level change events to listeners, such as a cache
invalidator or a websocket bridge, instead of polling the table. The payload
is JSON naming the table and the operation, so a listener can react to the
rows it cares about.

```python
--8<-- "examples/recipes/extensions/tcn.py"
```

## tsm_system_rows

TABLESAMPLE SYSTEM_ROWS for an exact-size random sample.

Use it to pull a fixed number of rows from a large table for previews,
profiling or test data, where plain TABLESAMPLE SYSTEM(percent) would give
an unpredictable count. It samples whole pages, so the rows are clustered by
page, which is fine for previews but not for unbiased statistics.

```python
--8<-- "examples/recipes/extensions/tsm_system_rows.py"
```

## tsm_system_time

TABLESAMPLE SYSTEM_TIME for a time-boxed sample.

Use it when a query must return within a time budget and any partial answer
is acceptable, such as a dashboard estimate over a big table. The number of
rows depends on how many pages were read before the clock ran out, so treat
the result as an estimate.

```python
--8<-- "examples/recipes/extensions/tsm_system_time.py"
```

## unaccent

Remove diacritics from text.

Use it so that searches for "hotel" also match "Hôtel", either by normalising
stored values or by putting the unaccent dictionary in a text search
configuration.

```python
--8<-- "examples/recipes/extensions/unaccent.py"
```

## vector

Vector similarity search with HNSW indexes (pgvector).

Use it for embeddings in the same database as the rest of the data, such as
nearest-neighbour lookup for semantic search or recommendations. Filtering
and joins stay in plain SQL, and the HNSW index makes the ORDER BY distance
LIMIT k query approximate but fast.

```python
--8<-- "examples/recipes/extensions/vector.py"
```
