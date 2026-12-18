# earthdistance

<!-- --8<-- [start:body] -->
Great-circle distance between points on Earth.

## What it is

`earthdistance` adds an `earth` type for a point on the Earth's surface given as
latitude and longitude, and functions that return the distance between two such
points in metres. It is built on the `cube` extension, which `earthdistance`
needs and which the recipe installs with it. It also provides `earth_box`, which
turns a point and a radius into a box that a GiST index can search.

## When to use it

Use it for "stores within 10 km" and "nearest branch" queries on latitude and
longitude. Distances are great-circle distances, which is accurate enough for
most business questions. If you need ellipsoidal accuracy, consider PostGIS.

## What the recipe does

1. Creates the extension with `cascade`, which also installs `cube`.
2. Creates a `branches` table of three cities with an `earth` column. It adds a
   GiST index on that column.
3. Computes the distance from London to Paris in metres and checks that it is
   between 340 km and 346 km.
4. Finds the branches within 100 km of a point near London. The query uses
   `earth_box` and `@>` with the index, then keeps only the rows whose exact
   distance is under 100 km. The only match is London.

Each check sits in an `assert`.

## Things to know

- `ll_to_earth` takes latitude first and longitude second. If both values are in
  range, swapping them gives a valid point in the wrong place.
- The distance treats the Earth as a sphere, so it is an approximation.
- `earth_box` returns a square box around the circle, so it includes some points
  outside the circle. The distance condition removes them.
- In a manual plan check on 2,000 rows, PostgreSQL used the GiST index for the box
  test and applied the distance test as a filter. The recipe does not check its
  own plan.

## Run it

```bash
pytest tests/test_extension_recipes.py -k earthdistance
```

## Further reading

[PostgreSQL manual: earthdistance](https://www.postgresql.org/docs/18/earthdistance.html)
<!-- --8<-- [end:body] -->
