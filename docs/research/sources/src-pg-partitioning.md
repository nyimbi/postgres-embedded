# src-pg-partitioning

- title: PostgreSQL documentation: Table Partitioning
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/ddl-partitioning.html
- fetched: 2026-12-18
- sha256: f91eafd04131a44ad64ab760c32f681332febc0fb73a0fb50f7c6a4a2f4a9b50
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'partition' selected from the stored markdown (passage 1)"

> Choosing the target number of partitions that the table should be divided into is also a critical decision to make. Not having enough partitions may mean that indexes remain too large and that data locality remains poor which could result in low cache hit ratios. However, dividing the table into too many partitions can also cause issues. Too many partitions can mean longer query planning times and higher memory consumption during both query planning and execution, as further described below. When choosing how to partition your table, it's also important to consider what changes may occur in the future. For example, if you choose to have one partition per customer and you currently have a small number of large customers, consider the implications if in several years you instead find yourself with a large number of small customers. In this case, it may be better to choose to partition by `HASH`

## Passage 2
- locator: "keyword 'partition' selected from the stored markdown (passage 2)"

> SET enable_partition_pruning = off; EXPLAIN SELECT count(*) FROM measurement WHERE logdate >= DATE '2008-01-01'; QUERY PLAN ----------------------------------------------------------------------------------- Aggregate (cost=188.76..188.77 rows=1 width=8) -> Append (cost=0.00..181.05 rows=3085 width=0) -> Seq Scan on measurement_y2006m02 (cost=0.00..33.12 rows=617 width=0) Filter: (logdate >= '2008-01-01'::date) -> Seq Scan on measurement_y2006m03 (cost=0.00..33.12 rows=617 width=0) Filter: (logdate >= '2008-01-01'::date) ... -> Seq Scan on measurement_y2007m11 (cost=0.00..33.12 rows=617 width=0) Filter: (logdate >= '2008-01-01'::date) -> Seq Scan on measurement_y2007m12 (cost=0.00..33.12 rows=617 width=0) Filter: (logdate >= '2008-01-01'::date) -> Seq Scan on measurement_y2008m01 (cost=0.00..33.12 rows=617 width=0) Filter: (logdate >= '2008-01-01'::date)

## Claim

Declarative partitioning splits a table by range, list or hash, enabling partition pruning and cheap bulk removal.

## Stop

Nothing about retention policy design.
