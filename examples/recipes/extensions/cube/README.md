# cube

<!-- --8<-- [start:body] -->
Multidimensional points and boxes.

## What it is

`cube` is a contrib module that stores points and boxes in any number of
dimensions. `cube(array[...])` makes a point. `cube(array[...], array[...])`
makes a box from two opposite corners. The module supplies distance and
containment operators, and a GiST index can serve nearest-neighbour ordering.
The `<->` operator is Euclidean distance, and `<@` tests containment.

## When to use it

Use it for vector-like data with a few dimensions, such as colours or feature
scores, when you need Euclidean distance.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `colours`, with an RGB point for each of four colours, and a GiST
   index on the `rgb` column.
3. Computes the distance between (0, 0) and (3, 4) with `cube_distance` and
   asserts that it is 5.0.
4. Orders the colours by distance to (150, 0, 0) and asserts that the two
   nearest are dark red and red.
5. Asserts that only white lies inside the box from (200, 200, 200) to
   (255, 255, 255), using `<@`.

## Things to know

- Distances from (150, 0, 0) are 11 to dark red, 105 to red and 150 to black,
  so those two are the nearest.
- `round(..., 2)` is defined for `numeric`, so the distance is cast before it is
  rounded.
- Red has zero green, which is below the box's lower corner of 200, so it lies
  outside the box.

## Run it

```bash
pytest tests/test_extension_recipes.py -k cube
```

## Further reading

[PostgreSQL manual: cube](https://www.postgresql.org/docs/18/cube.html)
<!-- --8<-- [end:body] -->
