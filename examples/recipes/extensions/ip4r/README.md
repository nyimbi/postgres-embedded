# ip4r

<!-- --8<-- [start:body] -->
IPv4 addresses and ranges with GiST indexing.

## What it is

`ip4r` adds IPv4 types. `ip4` holds one address. `ip4r` holds a range, which can
be written in CIDR notation such as `10.0.0.0/8`. Both come with containment and
overlap operators and a GiST operator class, so an index can find the ranges
that contain an address.

## When to use it

Use it for allow-lists, block lists and network ownership tables, where each row
is a network and the question is which networks an address falls in. If you only
store single addresses and never need containment queries, the built-in `inet`
type may be enough.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `networks`, with three CIDR blocks: `campus` as `10.0.0.0/8`, `office`
   as `192.168.10.0/24` and `vpn` as `172.16.0.0/12`. It also creates a GiST index
   on the `block` column.
3. Asks which block contains `10.20.30.40`. The `>>=` operator reads "contains or
   equals", with the block on the left. Only `campus` matches, and the assertion
   checks for exactly that one row.
4. Asks which block contains `192.168.10.7`. Only `office` matches.
5. Asks which block contains `8.8.8.8`. No block covers it, so the query returns
   no rows, and the assertion expects an empty list.

Each query ends in an `assert`, so the recipe fails loudly if the extension
returns anything else.

## Things to know

- `>>=` is "contains or equals". A block contains itself, and `10.0.0.0/8`
  contains `10.1.0.0/16`, but not the other way round.
- Each address in the queries is cast to `ip4`.
- With three rows the planner may skip the GiST index. The index matters on
  large tables.

## Run it

```bash
pytest tests/test_extension_recipes.py -k ip4r
```

## Further reading

[ip4r project](https://github.com/RhodiumToad/ip4r)
<!-- --8<-- [end:body] -->
