# src-geo-dbmanagement

- title: PostGIS documentation: Managing spatial data
- publisher: PostGIS project
- url: https://postgis.net/docs/using_postgis_dbmanagement.html
- fetched: 2026-12-18
- sha256: 3f59f886f92fba8f995667bcd16faf9d006862187cb1f2641b85b2201fe73e7d
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: keyword selection from the stored markdown

> WITH cases(label, geom, reason_pattern) AS (VALUES ('(j) disconnected interior', 'POLYGON ((10 140, 90 190, 130 170, 190 60, 160 10, 50 20, 10 140), (130 170, 10 140, 50 120, 110 110, 130 170))'::geometry, 'Interior is disconnected%'), ('(k) crossing rings', 'POLYGON ((10 140, 90 190, 130 170, 190 60, 160 10, 50 20, 10 140), (90 189, 10 139, 80 110, 110 130, 90 189))'::geometry, 'Self-intersection%'), ('(l) cut line', 'POLYGON ((10 100, 60 140, 60 190, 60 140, 130 170, 190 60, 160 10, 50 20, 10 100))'::geometry, 'Ring Self-intersection%'), ('(m) hole outside shell', 'POLYGON ((10 40, 10 100, 130 130, 190 80, 140 20, 50 10, 10 40), (81 143, 103 143, 112 162, 107 175, 89 183, 71 169, 81 143))'::geometry, 'Hole lies outside shell%') ) SELECT label, geom FROM cases WHERE NOT ST_IsValid(geom) AND ST_IsValidReason(geom) LIKE reason_pattern ORDER BY label;

## Passage 2
- locator: keyword selection from the stored markdown

> Because the polygon is so darned huge! Big areas are bad for two reasons: their bounds are huge, so the index tends to pull the feature no matter what query you run; the number of vertices is huge, and tests (distance, containment) have to traverse the vertex list at least once and sometimes N times (with N being the number of vertices in the other candidate feature). As with GEOMETRY, we recommend that when you have very large polygons, but are doing queries in small areas, you "denormalize" your geometric data into smaller chunks so that the index can effectively subquery parts of the object and so queries don't have to pull out the whole object every time. Please consult ST_Subdivide function documentation. Just because you *can* store all of Europe in one polygon doesn't mean you *should*. |

## Claim

PostGIS provides geometry and geography types with spatial indexes and operators for them.

## Stop

Not every function is documented on this page.
