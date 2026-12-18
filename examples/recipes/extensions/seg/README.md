# seg

<!-- --8<-- [start:body] -->
Line segments and ranges of floating-point numbers.

## What it is

`seg` adds one data type, `seg`, that stores an interval on the number line:
`5 .. 18`, `-10 .. 5`, or a single point such as `12`. It also keeps track of how
many significant digits you typed, so `1.50` and `1.5` are different values with
different precision. The type comes with the usual containment and overlap
operators and a GiST operator class, so an index can answer "which ranges
contain this value?" without scanning the table.

## When to use it

Use it for measurement bands, such as temperature ranges, dose ranges or
price bands, where each row covers an interval and queries ask what covers a
point or what overlaps another interval. If your bounds are integers, dates or
timestamps, PostgreSQL's built-in range types (`int4range`, `daterange`) are
the better fit. `seg` earns its place when the bounds are floating-point and the
number of significant digits matters.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `bands`, a table of three temperature bands, and a GiST index on
   the `range` column. The three bands touch at their edges: cold ends at 5
   where mild begins.
3. Asks which band contains 12 (`@>`, "contains"). Only `mild` does.
4. Asks which bands overlap `4 .. 6` (`&&`, "overlaps"). Both `cold` and `mild`
   do, because 4 to 6 straddles the shared edge at 5.
5. Checks that `19 .. 20` lies inside `18 .. 30` (`<@`, "is contained by"), as a
   direct expression with no table.

Each query ends in an `assert`, so the recipe fails loudly if the extension
returns anything else.

## Things to know

- `@>` means "left contains right" and `<@` is its mirror image. Reading them
  as an arrow pointing at the container helps.
- Edges are inclusive, so a value exactly at 5 is in both `cold` and `mild`.
- With only three rows the planner will scan the table rather than use the
  index. The index matters once the table has thousands of rows.

## Run it

```bash
pytest tests/test_extension_recipes.py -k seg
```

## Further reading

[PostgreSQL manual: seg](https://www.postgresql.org/docs/18/seg.html)
<!-- --8<-- [end:body] -->
