# src-geo-stisvalid

- title: PostGIS documentation: ST_IsValid
- publisher: PostGIS project
- url: https://postgis.net/docs/ST_IsValid.html
- fetched: 2026-12-18
- sha256: 61ac9be7f0ab61a15308fd87c8cc9fb318abe355317b0a16ce7cb3e67aee79bc
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'CREATE TEMP TABLE invalid_geometry_colum' in the stored markdown"

> CREATE TEMP TABLE invalid_geometry_columns ( table_name text, column_name text, invalid_count bigint ); DO $$ DECLARE rec record; invalid_count bigint; BEGIN FOR rec IN SELECT f_table_schema, f_table_name, f_geometry_column FROM geometry_columns ORDER BY f_table_schema, f_table_name, f_geometry_column LOOP EXECUTE format( 'SELECT count(*) FROM %I.%I WHERE NOT ST_IsValid(%I, 0)', rec.f_table_schema, rec.f_table_name, rec.f_geometry_column ) INTO invalid_count; IF invalid_count > 0 THEN INSERT INTO invalid_geometry_columns VALUES ( format('%I.%I', rec.f_table_schema, rec.f_table_name), rec.f_geometry_column, invalid_count ); END IF; END LOOP; END; $$; SELECT * FROM invalid_geometry_columns;

## Passage 2
- locator: "passage starting 'Tests if an ST_Geometry value is well-fo' in the stored markdown"

> Tests if an ST_Geometry value is well-formed and valid in 2D according to the OGC rules. For geometries with 3 and 4 dimensions, the validity is still only tested in 2 dimensions. For geometries that are invalid, a PostgreSQL NOTICE is emitted providing details of why it is not valid.

## Claim

ST_IsValid tests a geometry and ST_IsValidReason explains why it is invalid.

## Stop

Nothing about repair (ST_MakeValid) on this page.
