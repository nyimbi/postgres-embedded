# src-pg-pgstattuple
- title: PostgreSQL documentation: pgstattuple
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/pgstattuple.html
- fetched: 2026-12-18
- sha256: 97eecc5d741a2e51711e97b75c77092c68a204448ca79ad2016e9cdc3cc26300
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'test=> SELECT * FROM pgstattuple_approx(' in the stored markdown"
- locator: "passage starting 'test=> SELECT * FROM pgstattuple_approx(' in the stored markdown"

## Passage 1
- locator: "passage starting 'test=> SELECT * FROM pgstattuple_approx(' in the stored markdown"

> test=> SELECT * FROM pgstattuple_approx('pg_catalog.pg_proc'::regclass); -[ RECORD 1 ]--------+------- table_len | 573440 scanned_percent | 2 approx_tuple_count | 2740 approx_tuple_len | 561210 approx_tuple_percent | 97.87 dead_tuple_count | 0 dead_tuple_len | 0 dead_tuple_percent | 0 approx_free_space | 11996 approx_free_percent | 2.09

## Passage 2
- locator: "passage starting "test=> SELECT * FROM pgstattuple('pg_cat" in the stored markdown"

> test=> SELECT * FROM pgstattuple('pg_catalog.pg_proc'); -[ RECORD 1 ]------+------- table_len | 458752 tuple_count | 1470 tuple_len | 438896 tuple_percent | 95.67 dead_tuple_count | 11 dead_tuple_len | 3157 dead_tuple_percent | 0.69 free_space | 8932 free_percent | 1.95

## Passage 3
- locator: "passage starting 'tries to avoid the full-table scan and r' in the stored markdown"

> tries to avoid the full-table scan and returns exact dead tuple statistics along with an approximation of the number and size of live tuples and free space.

## Passage 4
- locator: "passage starting 'always performs a full-table scan and re' in the stored markdown"

> always performs a full-table scan and returns an exact count of live and dead tuples (and their sizes) and free space, `pgstattuple_approx`

## Claim

pgstattuple reports the fraction of dead tuples and free space in a table, the measurement a bloat report needs.

## Stop

Nothing about reclamation.
