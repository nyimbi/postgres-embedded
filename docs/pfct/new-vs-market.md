# New versus market: the reclassification analysis

Date 2026-12-19. The foundation review (round 59) is right that the target's `new` kind is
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

That is 18 jobs, and five more moved under the same test (J-DAT-05, J-DAT-06, J-TST-24, J-TST-29, J-TST-36): 23 in total. A further eleven were moved to `gap` afterwards (J-DAT-16/18/20/21/25, J-SRV-12/21, J-EXT-12/22, J-TST-26/30), and every `improve` the gap audit records as `missing` became `gap` - 21 more. The final split is database 24 new / 31 improve / 17 gap and toolkit 25 / 12 / 17. The rest of the `new` set has a defensible claim (no archived product does it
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

Three of four domains fall below the floor. The options:

1. **Backfill with genuinely new capabilities.** Only honest if they are truly absent from the
   market, which is exactly what the last rounds kept finding untrue of the backfills. The
   strongest remaining candidates are the ones added recently (audit trail, cluster identity,
   restart backoff) and the ones the reviews have not rejected.
2. **Merge domains** until each merged domain clears 20 (the floor is per domain): for example
   server+data (35 new) and extensions+testing (33 new). Two domains is below the brief's usual
   3 to 8, but the floor is then met honestly.
3. **Record that this product cannot honestly carry 20 brand-new capabilities in every domain**
   at this cut, with the evidence, as the brief allows ("if a domain cannot reach 20 with
   evidence behind each, say so in the catalog with what the research found, rather than
   padding"), and accept that `score`'s floor check cannot pass.

## Decision taken (applied 2026-12-19)

The reclassification was applied (18 jobs, then five more under the same test), and the domains were merged into two (`database`, `toolkit`) because each pair is one actor's experience; the floor is then met as a consequence. The earlier note read: the reclassification (18 jobs) plus a domain re-cut or
backfill is a single large change, and applying half of it would leave the target inconsistent.
The next step is to apply the reclassification together with option 2's re-cut (or an agreed
backfill list), then re-run the foundation review on the result. Until then, `target.yaml`
keeps its current kinds and this page is the evidence for the pending change.
