# src-geo-stisvalid
- title: PostGIS documentation: ST_IsValid
- publisher: PostGIS project
- url: https://postgis.net/docs/ST_IsValid.html
- fetched: 2026-12-18
- sha256: 61ac9be7f0ab61a15308fd87c8cc9fb318abe355317b0a16ce7cb3e67aee79bc
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'CREATE TEMP TABLE invalid_geometry_colum' in the stored markdown"
- locator: "passage starting 'Tests if an ST_Geometry value is well-fo' in the stored markdown"

## Passage 1
- locator: "selected from the stored markdown"

>         SELECT f_table_schema, f_table_name, f_geometry_column\

## Passage 2
- locator: "selected from the stored markdown"

> Tests if an ST_Geometry value is well-formed and valid in 2D according to the OGC rules. For geometries with 3 and 4 dimensions, the validity is still only tested in 2 dimensions. For geometries that are invalid, a PostgreSQL NOTICE is emitted providing details of why it is not valid.

## Passage 3
- locator: "selected from the stored markdown"

> [ST_IsSimple](ST_IsSimple.html "ST_IsSimple"){.xref}, [ST_IsValidReason](ST_IsValidReason.html "ST_IsValidReason"){.xref}, [ST_IsValidDetail](ST_IsValidDetail.html "ST_IsValidDetail"){.xref},

## Passage 4
- locator: "selected from the stored markdown"

> For the version with the `flags`{.varname} parameter, supported values are documented in [ST_IsValidDetail](ST_IsValidDetail.html "ST_IsValidDetail"){.xref} This version does not print a NOTICE explaining invalidity.

## Claim

ST_IsValid tests a geometry and ST_IsValidReason explains why it is invalid.

## Stop

Nothing about repair (ST_MakeValid) on this page.
