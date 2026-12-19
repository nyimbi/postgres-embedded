# src-pg-amcheck
- title: PostgreSQL documentation: amcheck
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/amcheck.html
- fetched: 2026-12-18
- sha256: f7eaa6fa3bdc1fe32d7b09cf9db7189892701fa13e7622c578e27649493c9f31
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'test=# SELECT bt_index_check(index => c.' in the stored markdown"
- locator: "passage starting 'test=# SELECT bt_index_check(index => c.' in the stored markdown"
- locator: "passage starting 'test=# SELECT bt_index_check(index => c.' in the stored markdown"

## Passage 1
- locator: "passage starting 'test=# SELECT bt_index_check(index => c.' in the stored markdown"

> test=# SELECT bt_index_check(index => c.oid, heapallindexed => i.indisunique), c.relname, c.relpages FROM pg_index i JOIN pg_opclass op ON i.indclass[0] = op.oid JOIN pg_am am ON op.opcmethod = am.oid JOIN pg_class c ON i.indexrelid = c.oid JOIN pg_namespace n ON c.relnamespace = n.oid WHERE am.amname = 'btree' AND n.nspname = 'pg_catalog' -- Don't check temp tables, which may be from another session: AND c.relpersistence != 't' -- Function may throw an error when this is omitted: AND c.relkind = 'i' AND i.indisready AND i.indisvalid ORDER BY c.relpages DESC LIMIT 10; bt_index_check | relname | relpages ----------------+---------------------------------+---------- | pg_depend_reference_index | 43 | pg_depend_depender_index | 40 | pg_proc_proname_args_nsp_index | 31 | pg_description_o_c_o_index | 21 | pg_attribute_relid_attnam_index | 14 | pg_proc_oid_index | 10 | pg_attribute_relid_attnum_index | 9 | pg_amproc_fam_proc_index | 5 | pg_amop_opr_fam_index | 5 | pg_amop_fam_strat_index | 5 (10 rows)

## Passage 2
- locator: "passage starting 'This example shows a session that perfor' in the stored markdown"

> This example shows a session that performs verification of the 10 largest catalog indexes in the database “test”. Verification of the presence of heap tuples as index tuples is requested for the subset that are unique indexes. Since no error is raised, all indexes tested appear to be logically consistent. Naturally, this query could easily be changed to call `bt_index_check`

## Passage 3
- locator: "passage starting 'will check that no more than one among d' in the stored markdown"

> will check that no more than one among duplicate entries in unique index is visible. When a routine, lightweight test for corruption is required in a live production environment, using `bt_index_check`

## Passage 4
- locator: "passage starting '`verify_heapam(relation regclass, on_err' in the stored markdown"

> `verify_heapam(relation regclass, on_error_stop boolean, check_toast boolean, skip text, startblock bigint, endblock bigint, blkno OUT bigint, offnum OUT integer, attnum OUT integer, msg OUT text) returns setof record`

## Passage 5
- locator: "passage starting 'The B-Tree checking functions verify var' in the stored markdown"

> The B-Tree checking functions verify various *invariants* in the structure of the representation of particular relations. The correctness of the access method functions behind index scans and other important operations relies on these invariants always holding. For example, certain functions verify, among other things, that all B-Tree pages have items in “logical” order (e.g., for B-Tree indexes on `text`

## Passage 6
- locator: "passage starting "'s additional verification is more likel" in the stored markdown"

> 's additional verification is more likely to detect various pathological cases. These cases may involve an incorrectly implemented B-Tree operator class used by the index that is checked, or, hypothetically, undiscovered bugs in the underlying B-Tree index access method code. Note that `bt_index_parent_check`

## Claim

amcheck verifies the logical and structural integrity of btree indexes and heap-relation consistency.

## Stop

Nothing about automatic repair: it verifies, it does not fix.
