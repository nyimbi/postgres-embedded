# src-geo-dbmanagement
- title: PostGIS documentation: Managing spatial data
- publisher: PostGIS project
- url: https://postgis.net/docs/using_postgis_dbmanagement.html
- fetched: 2026-12-18
- sha256: 3f59f886f92fba8f995667bcd16faf9d006862187cb1f2641b85b2201fe73e7d
- conversion: trafilatura 2.0 (markdown)
- locator: keyword selection from the stored markdown
- locator: keyword selection from the stored markdown

## Passage 1
- locator: "passage starting 'WITH cases(label, geom, reason_pattern) ' in the stored markdown"

> WITH cases(label, geom, reason_pattern) AS (VALUES ('(j) disconnected interior', 'POLYGON ((10 140, 90 190, 130 170, 190 60, 160 10, 50 20, 10 140), (130 170, 10 140, 50 120, 110 110, 130 170))'::geometry, 'Interior is disconnected%'), ('(k) crossing rings', 'POLYGON ((10 140, 90 190, 130 170, 190 60, 160 10, 50 20, 10 140), (90 189, 10 139, 80 110, 110 130, 90 189))'::geometry, 'Self-intersection%'), ('(l) cut line', 'POLYGON ((10 100, 60 140, 60 190, 60 140, 130 170, 190 60, 160 10, 50 20, 10 100))'::geometry, 'Ring Self-intersection%'), ('(m) hole outside shell', 'POLYGON ((10 40, 10 100, 130 130, 190 80, 140 20, 50 10, 10 40), (81 143, 103 143, 112 162, 107 175, 89 183, 71 169, 81 143))'::geometry, 'Hole lies outside shell%') ) SELECT label, geom FROM cases WHERE NOT ST_IsValid(geom) AND ST_IsValidReason(geom) LIKE reason_pattern ORDER BY label;

## Passage 2
- locator: "passage starting 'Because the polygon is so darned huge! B' in the stored markdown"

> Because the polygon is so darned huge! Big areas are bad for two reasons: their bounds are huge, so the index tends to pull the feature no matter what query you run; the number of vertices is huge, and tests (distance, containment) have to traverse the vertex list at least once and sometimes N times (with N being the number of vertices in the other candidate feature). As with GEOMETRY, we recommend that when you have very large polygons, but are doing queries in small areas, you "denormalize" your geometric data into smaller chunks so that the index can effectively subquery parts of the object and so queries don't have to pull out the whole object every time. Please consult ST_Subdivide function documentation. Just because you *can* store all of Europe in one polygon doesn't mean you *should*. |

## Passage 3
- locator: "passage starting 'Many of the functions provided by PostGI' in the stored markdown"

> Many of the functions provided by PostGIS rely on the assumption that geometry arguments are valid. For example, it does not make sense to calculate the area of a polygon that has a hole defined outside of the polygon, or to construct a polygon from a non-simple boundary line. Assuming valid geometric inputs allows functions to operate more efficiently, since they do not need to check for topological correctness. (Notable exceptions are that zero-length lines and polygons with inversions are generally handled correctly.) Also, most PostGIS functions produce valid geometry output if the inputs are valid. This allows PostGIS functions to be chained together safely.

## Passage 4
- locator: "passage starting 'Generally, PostGIS functions do not requ' in the stored markdown"

> Generally, PostGIS functions do not require geometric arguments to be simple. Simplicity is primarily used as a basis for defining geometric validity. It is also a requirement for some kinds of spatial data models (for example, linear networks often disallow lines that cross). Multipoint and linear geometry can be made simple using ST_UnaryUnion.

## Passage 5
- locator: "passage starting 'The B-tree index method commonly used fo' in the stored markdown"

> The B-tree index method commonly used for attribute data is not very useful for spatial data, since it only supports storing and querying data in a single dimension. Data such as geometry (which has 2 or more dimensions) requires an index method that supports range query across all the data dimensions. One of the key advantages of PostgreSQL for spatial data handling is that it offers several kinds of index methods which work well for multi-dimensional data: GiST, BRIN and SP-GiST indexes.

## Claim

PostGIS provides geometry and geography types with spatial indexes and operators for them.

## Stop

Not every function is documented on this page.
