# h3

<!-- --8<-- [start:body] -->
Uber's hexagonal hierarchical spatial index.

## What it is

`h3` adds the `h3index` type and a set of functions for the H3 grid. H3 divides
the Earth into hexagonal cells at 16 resolutions. Each point maps to one cell
per resolution, and each cell has a fixed set of neighbours. Resolution 0 has
the largest cells. Resolution 15 has the smallest.

This is a third-party extension, maintained as the h3-pg project. It is bundled
with this build.

## When to use it

Use it to group points into areas without writing geometry code: a heatmap of
pickups, a count of events per neighbourhood, or a search for everything within
k rings of a location. Two points in the same cell are in the same area, so
`GROUP BY cell` is a straightforward aggregate. Pick the resolution to match the
scale of the question, since finer cells give more groups.

## What the recipe does

1. Creates the extension.
2. Creates a `pickups` table with two points in Nairobi and an `h3index`
   column. It then fills the column with each point's cell at resolution 9.
3. Reads both cells back and takes the first as the centre. The two pickups
   are a few hundred metres apart, so they are in one cell or in neighbouring
   cells. In this build they share a cell.
4. Checks that the centre cell has resolution 9.
5. Counts the cells in `h3_grid_disk(centre, 1)`. The result is 7: the centre
   and its six neighbours.

Each check sits in an `assert`. The recipe returns the centre cell.

## Things to know

- `point(x, y)` is read as longitude first, then latitude. The recipe's
  Nairobi point is `point(36.8219, -1.2921)`. Swapping the two values is still
  valid input, but it gives a different cell.
- A resolution-9 cell covers about 0.1 square kilometre. Each step up in
  resolution divides the area by about seven.
- Every cell has six neighbours except the twelve pentagon cells in the grid,
  which have five. A disk of radius 1 around a pentagon has 6 cells, not 7.
- The cell value is stored in a column of type `h3index`. Cast text to it with
  `'...'::h3index` when you write a literal, as the recipe does.

## Run it

```bash
pytest tests/test_extension_recipes.py -k h3
```

## Further reading

[h3-pg on GitHub](https://github.com/zachasme/h3-pg)
<!-- --8<-- [end:body] -->
