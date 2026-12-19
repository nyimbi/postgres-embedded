# src-pg-partitioning
- title: PostgreSQL documentation: Table Partitioning
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/ddl-partitioning.html
- fetched: 2026-12-18
- sha256: f91eafd04131a44ad64ab760c32f681332febc0fb73a0fb50f7c6a4a2f4a9b50
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'Choosing the target number of partitions' in the stored markdown"
- locator: "passage starting 'Choosing the target number of partitions' in the stored markdown"
- locator: "passage starting 'Choosing the target number of partitions' in the stored markdown"
- locator: "passage starting 'Choosing the target number of partitions' in the stored markdown"
- locator: "passage starting 'Choosing the target number of partitions' in the stored markdown"
- locator: "passage starting 'Choosing the target number of partitions' in the stored markdown"
- locator: "passage starting 'Choosing the target number of partitions' in the stored markdown"

## Passage 1
- locator: "passage starting 'Choosing the target number of partitions' in the stored markdown"

> Choosing the target number of partitions that the table should be divided into is also a critical decision to make. Not having enough partitions may mean that indexes remain too large and that data locality remains poor which could result in low cache hit ratios. However, dividing the table into too many partitions can also cause issues. Too many partitions can mean longer query planning times and higher memory consumption during both query planning and execution, as further described below. When choosing how to partition your table, it's also important to consider what changes may occur in the future. For example, if you choose to have one partition per customer and you currently have a small number of large customers, consider the implications if in several years you instead find yourself with a large number of small customers. In this case, it may be better to choose to partition by `HASH`

## Passage 2
- locator: "passage starting 'SET enable_partition_pruning = off; EXPL' in the stored markdown"

> SET enable_partition_pruning = off; EXPLAIN SELECT count(*) FROM measurement WHERE logdate >= DATE '2008-01-01'; QUERY PLAN ----------------------------------------------------------------------------------- Aggregate (cost=188.76..188.77 rows=1 width=8) -> Append (cost=0.00..181.05 rows=3085 width=0) -> Seq Scan on measurement_y2006m02 (cost=0.00..33.12 rows=617 width=0) Filter: (logdate >= '2008-01-01'::date) -> Seq Scan on measurement_y2006m03 (cost=0.00..33.12 rows=617 width=0) Filter: (logdate >= '2008-01-01'::date) ... -> Seq Scan on measurement_y2007m11 (cost=0.00..33.12 rows=617 width=0) Filter: (logdate >= '2008-01-01'::date) -> Seq Scan on measurement_y2007m12 (cost=0.00..33.12 rows=617 width=0) Filter: (logdate >= '2008-01-01'::date) -> Seq Scan on measurement_y2008m01 (cost=0.00..33.12 rows=617 width=0) Filter: (logdate >= '2008-01-01'::date)

## Passage 3
- locator: "passage starting 'While the built-in declarative partition' in the stored markdown"

> While the built-in declarative partitioning is suitable for most common use cases, there are some circumstances where a more flexible approach may be useful. Partitioning can be implemented using table inheritance, which allows for several features not supported by declarative partitioning, such as:

## Passage 4
- locator: "passage starting 'constraints — which gives it its name — ' in the stored markdown"

> constraints — which gives it its name — whereas partition pruning uses the table's partition bounds, which exist only in the case of declarative partitioning. Another difference is that constraint exclusion is only applied at plan time; there is no attempt to remove partitions at execution time.

## Passage 5
- locator: "passage starting 'Declarative partitioning only supports r' in the stored markdown"

> Declarative partitioning only supports range, list and hash partitioning, whereas table inheritance allows data to be divided in a manner of the user's choosing. (Note, however, that if constraint exclusion is unable to prune child tables effectively, query performance might be poor.)

## Passage 6
- locator: "passage starting 'Triggers or rules will be needed to rout' in the stored markdown"

> Triggers or rules will be needed to route rows to the desired child table, unless the application is explicitly aware of the partitioning scheme. Triggers may be complicated to write, and will be much slower than the tuple routing performed internally by declarative partitioning.

## Passage 7
- locator: "passage starting 'Create several “child” tables that each ' in the stored markdown"

> Create several “child” tables that each inherit from the root table. Normally, these tables will not add any columns to the set inherited from the root. Just as with declarative partitioning, these tables are in every way normal PostgreSQL tables (or foreign tables).

## Passage 8
- locator: "passage starting 'For declarative partitioning, partitions' in the stored markdown"

> For declarative partitioning, partitions must have exactly the same set of columns as the partitioned table, whereas with table inheritance, child tables may have extra columns not present in the parent.

## Passage 9
- locator: "passage starting 'Bulk loads and deletes can be accomplish' in the stored markdown"

> Bulk loads and deletes can be accomplished by adding or removing partitions, if the usage pattern is accounted for in the partitioning design. Dropping an individual partition using `DROP TABLE`

## Claim

Declarative partitioning splits a table by range, list or hash, enabling partition pruning and cheap bulk removal.

## Stop

Nothing about retention policy design.
