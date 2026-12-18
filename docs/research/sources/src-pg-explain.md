# src-pg-explain

- title: PostgreSQL documentation: Using EXPLAIN
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/using-explain.html
- fetched: 2026-12-18
- sha256: 91fddc2a96d73094e4eac366081c1692567e95a336ca56dc49347e54e27cb644
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'EXPLAIN ANALYZE' selected from the stored markdown (passage 1)"

> EXPLAIN ANALYZE SELECT * FROM tenk1 t1, tenk2 t2 WHERE t1.unique1 < 100 AND t1.unique2 = t2.unique2 ORDER BY t1.fivethous; QUERY PLAN -------------------------------------------------------------------------------------------------------------------------------------------- Sort (cost=713.05..713.30 rows=100 width=488) (actual time=2.995..3.002 rows=100.00 loops=1) Sort Key: t1.fivethous Sort Method: quicksort Memory: 74kB Buffers: shared hit=440 -> Hash Join (cost=226.23..709.73 rows=100 width=488) (actual time=0.515..2.920 rows=100.00 loops=1) Hash Cond: (t2.unique2 = t1.unique2) Buffers: shared hit=437 -> Seq Scan on tenk2 t2 (cost=0.00..445.00 rows=10000 width=244) (actual time=0.026..1.790 rows=10000.00 loops=1) Buffers: shared hit=345 -> Hash (cost=224.98..224.98 rows=100 width=244) (actual time=0.476..0.477 rows=100.00 loops=1) Buckets: 1024 Batches: 1 Memory Usage: 35kB Buffers: shared hit=92 -> Bitmap Heap Scan on tenk1 t1 (cost=5.06..224.98 rows=100 width=244) (actual time=0.030..0.450 rows=100.00 loops=1) Recheck Cond: (unique1 < 100) Heap Blocks: exact=90 Buffers: shared hit=92 -> Bitmap Index Scan on tenk1_unique1 (cost=0.00..5.04 rows=100 width=0) (actual time=0.013..0.013 rows=100.00 loops=1) Index Cond: (unique1 < 100) Index Searches: 1 Buffers: shared hit=2 Planning: Buffers: shared hit=12 Planning Time: 0.187 ms Execution Time: 3.036 ms

## Passage 2
- locator: "keyword 'EXPLAIN ANALYZE' selected from the stored markdown (passage 2)"

> SET min_parallel_table_scan_size = 0; SET parallel_tuple_cost = 0; SET parallel_setup_cost = 0; EXPLAIN ANALYZE SELECT * FROM tenk1 t1, tenk2 t2 WHERE t1.unique1 < 10 AND t1.unique2 = t2.unique2; QUERY PLAN ------------------------------------------------------------------------------------------------------------------------------------------ Gather (cost=4.65..70.96 rows=10 width=488) (actual time=1.161..11.655 rows=10.00 loops=1) Workers Planned: 2 Workers Launched: 2 Buffers: shared hit=78 read=6 -> Nested Loop (cost=4.65..70.96 rows=4 width=488) (actual time=0.247..0.317 rows=3.33 loops=3) Buffers: shared hit=78 read=6 -> Parallel Bitmap Heap Scan on tenk1 t1 (cost=4.36..39.31 rows=4 width=244) (actual time=0.228..0.249 rows=3.33 loops=3) Recheck Cond: (unique1 < 10) Heap Blocks: exact=10 Buffers: shared hit=54 -> Bitmap Index Scan on tenk1_unique1 (cost=0.00..4.36 rows=10 width=0) (actual time=0.438..0.439 rows=10.00 loops=1) Index Cond: (unique1 < 10) Index Searches: 1 Buffers: shared hit=2 -> Index Scan using tenk2_unique2 on tenk2 t2 (cost=0.29..7.90 rows=1 width=244) (actual time=0.016..0.017 rows=1.00 loops=10) Index Cond: (unique2 = t1.unique2) Index Searches: 10 Buffers: shared hit=24 read=6 Planning: Buffers: shared hit=327 read=3 Planning Time: 4.781 ms Execution Time: 11.858 ms (22 rows)

## Claim

EXPLAIN ANALYZE executes a query and reports actual row counts and timings against estimates.

## Stop

Nothing about plan-regression detection across versions.
