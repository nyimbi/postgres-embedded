# New versus market: the reclassification analysis

Date 2026-12-19 (updated 2027-01-02 for consistency with `target.yaml` counts). The foundation review (round 59) is right that the target's `new` kind is
defined against the product, not the market: the kit says `new` means "no product does it,
checked against the competitors' documentation". This page records, job by job, the evidence
that the benchmark already does the job, and what reclassifying would do to each domain's floor.

## Method

For each flagged job, read its own `benchmark` (product, `does`) and decide: does that product
already deliver the job's `done` state? If yes, the honest kind is `improve` (we do it today,
must do it better) or `gap` (the competitor does it, we do not). A job stays `new` only when no
archived product does it.

## The flagged jobs

| Job | Benchmark already does | Honest kind |
|---|---|---|
| J-SRV-07 graceful drain | pg_ctl's shutdown modes wait for sessions (smart) | improve |
| J-SRV-10 case-insensitive search | citext, and nondeterministic collations are native | improve |
| J-SRV-23 detached supervisor | systemd restarts a service (Restart=) | improve |
| J-SRV-25 log rotation | PostgreSQL itself rotates by size; logrotate prunes | improve |
| J-SRV-26 read-only exploration | PostgreSQL's default_transaction_read_only | improve |
| J-SRV-40 terminate the blocker | pg_activity lists blocking queries and terminates backends | improve |
| J-SRV-44 restart backoff | systemd's StartLimit/RestartSec | improve |
| J-EXT-11 spatial index | PostgreSQL/PostGIS provide GiST indexes | improve |
| J-EXT-15 cypher parameters | AGE runs cypher as SQL functions with arguments | improve |
| J-EXT-18 fuzzy search | pg_trgm provides similarity and GIN indexes | improve |
| J-EXT-20 h3 bucketing | h3-pg provides the functions and index operators | improve |
| J-TST-16 snapshots | pytest-snapshot compares and accepts snapshots | improve |
| J-TST-25 mutation score | mutmut runs mutation testing | improve |
| J-TST-27 in-database assertions | pgTAP provides them | improve |
| J-TST-33 race test | PostgreSQL's isolation tester exists | improve |
| J-TST-35 soak leak count | pytest-leaks detects leaks | improve |
| J-DAT-12 advisory locks | PostgreSQL provides session and transaction advisory locks | improve |
| J-DAT-26 warm standby | PostgreSQL's hot standby is a documented feature | improve |

That is 18 jobs, and five more moved under the same test (J-DAT-05, J-DAT-06, J-TST-24, J-TST-29, J-TST-36): 23 in total. A further eleven were moved to `gap` afterwards (J-DAT-16/18/20/21/25, J-SRV-12/21, J-EXT-12/22, J-TST-26/30), and every `improve` the gap audit records as `missing` became `gap`. The current split recorded in `target.yaml` `counts:` is 23 new / 43 improve / 64 gap (130 jobs) in one domain (`product`). The rest of the `new` set has a defensible claim (no archived product does it
as a wrapped, verified capability with the target's edge), but several of those are close calls
(J-SRV-04 fault injection, J-SRV-05 metrics export, J-SRV-06 WAL budget, J-SRV-12 lock
forensics, J-SRV-16 socket isolation, J-SRV-18 start forensics, J-SRV-24 crash verdict,
J-SRV-17 side-by-side versions, J-SRV-28 DSN forms).

## What reclassifying did to the floors (pre-merge record)

| Domain | new today | after the 18 moves | floor |
|---|---|---|---|
| server | 20 | 15 | 20 |
| data | 22 | 20 | 20 |
| extensions | 21 | 17 | 20 |
| testing | 20 | 16 | 20 |

Three of four domains fell below the floor. The options considered:

1. **Backfill with genuinely new capabilities.** Only honest if they are truly absent from the
   market.
2. **Merge domains** until each merged domain clears 20. A single `product` domain (23 new) clears the floor.
3. **Record the shortfall** and accept that `score`'s floor check cannot pass.

## Decision taken (applied 2026-12-19, recorded)

The reclassification was applied (18 jobs, then five more under the same test), and the domains were merged into one domain (`product`) because the per-input/per-area new counts could not honestly support multiple 20-new domains. The single-domain cut is an explicit, disclosed owner decision recorded in `aim.md` and `target.yaml` (`domain_rationale`, `counts:`). The floor is met as a consequence (23 >= 20) and the trade-off is stated rather than hidden.
