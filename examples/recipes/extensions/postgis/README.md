# postgis

<!-- --8<-- [start:body] -->
Spatial types, distances and indexes.

## What it is

PostGIS adds spatial data types and functions to PostgreSQL. This recipe uses the
`geography` type, which stores longitude and latitude and measures distances on the
surface of the Earth. A GiST index on the column lets proximity queries avoid
checking every row.

## When to use it

Use it when the application stores coordinates and must answer questions such as
"how far apart are these two points" or "what is within 5 km of here". The
`geography` type returns distances in metres, so you do not need to pick a local
map projection first.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `cities` with a `geography(point, 4326)` column, inserts three cities
   as EWKT text, and adds a GiST index on the column.
3. Calls `st_distance` between London and Paris and asserts that the result is
   between 330 km and 360 km. The true value is about 344 km.
4. Calls `st_dwithin` with a point in central London and a radius of 50 km, and
   asserts that only London comes back.

## Things to know

- SRID 4326 is WGS 84, the longitude and latitude system used by GPS.
- In `POINT(x y)` the longitude comes first, then the latitude.
- A `geography` value measures on the spheroid and returns metres. A `geometry`
  value measures in the units of its coordinate system, which are degrees for
  SRID 4326.
- `st_dwithin` can use the GiST index. `st_distance` on its own does not narrow the
  rows first, so proximity queries should use `st_dwithin`.
- The recipe's assertions use a range for the London to Paris distance rather than
  an exact value, so they do not depend on the exact spheroid calculation.

## Run it

```bash
pytest tests/test_extension_recipes.py -k postgis
```

## Further reading

[PostGIS project](https://postgis.net/)
<!-- --8<-- [end:body] -->
