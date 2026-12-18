# pageinspect

<!-- --8<-- [start:body] -->
Look inside table and index pages.

## What it is

`pageinspect` reads the raw 8 kB pages of tables and indexes and decodes them.
`get_raw_page` returns a page, `page_header` decodes its header, and
`heap_page_items` lists the line pointers and tuples on a table page. It also has
functions for index pages.

## When to use it

Use it to answer storage questions: how rows are packed on a page, how much free
space a page has, or what dead tuples look like before vacuum removes them. It is
a debugging tool, not something to query from an application.

Its functions are restricted to superusers by default. The recipe runs as the
`postgres` role of the throwaway server, which is a superuser.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `notes` and inserts three rows. Rows this small all land on block 0,
   the first page of the table.
3. Decodes page 0 with `page_header(get_raw_page('notes', 0))`. The check expects
   a page size of 8192 bytes, and `lower` below `upper`. `lower` is the end of the
   line pointer array, and `upper` is the start of the tuple data, so the gap
   between them is free space.
4. Lists the line pointers on page 0 with `heap_page_items`. The check expects
   pointers 1, 2 and 3, one for each inserted row. The recipe returns the items
   with their `lp_flags` values, and does not check those flags.

Each check ends in an `assert`, so the recipe fails loudly if the extension
returns anything else.

## Things to know

- `heap_page_items` shows the raw items on the page. Dead tuples appear there
  even though a normal query does not return them.
- Page 0 is the first page of the table. A table of many pages needs other block
  numbers.
- The pages are read as they are on disk, so the output is about storage, not
  about what a query sees.

## Run it

```bash
pytest tests/test_extension_recipes.py -k pageinspect
```

## Further reading

[PostgreSQL manual: pageinspect](https://www.postgresql.org/docs/18/pageinspect.html)
<!-- --8<-- [end:body] -->
