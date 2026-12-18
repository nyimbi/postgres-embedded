# btree_gist

<!-- --8<-- [start:body] -->
B-tree operator classes for GiST indexes.

## What it is

`btree_gist` is a contrib module. It adds B-tree operator classes for scalar
types such as `int` and `text` to GiST indexes. An exclusion constraint can then
combine an equality test on a scalar column with an overlap test on a range
column, inside one GiST index.

## When to use it

Use it to stop two rows from claiming the same thing at the same time, such as
two bookings for the same room over overlapping periods. The check runs inside
the database, so two sessions that write at the same moment cannot both succeed.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `bookings` with an exclusion constraint. A new row conflicts with an
   existing one only when the rooms are equal and the time ranges overlap.
   Inserts two adjacent bookings for room 101.
3. Tries to book room 101 from 09:30 to 10:30, which overlaps the 09:00 booking.
   The insert must fail with the constraint `bookings_room_during_excl`.
4. Books room 102 for the same time, which succeeds, then asserts that the table
   holds three rows.

## Things to know

- `during` is a `tsrange`. A range written `[start, end)` includes its start and
  excludes its end, so bookings that meet at 10:00 do not overlap. That is why
  09:00 to 10:00 and 10:00 to 11:00 can both be stored.
- PostgreSQL names the constraint from its table and columns, here
  `bookings_room_during_excl`. The recipe checks for that name in the error.
- The psql wrapper raises `PsqlError` when psql fails. The recipe catches that
  error to confirm the rejection. If the overlapping insert were accepted, the
  `else` branch fails the recipe.

## Run it

```bash
pytest tests/test_extension_recipes.py -k btree_gist
```

## Further reading

[PostgreSQL manual: btree_gist](https://www.postgresql.org/docs/18/btree-gist.html)
<!-- --8<-- [end:body] -->
