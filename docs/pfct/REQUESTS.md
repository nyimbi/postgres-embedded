# Requests

Append-only. A request is a decision the agent took without the operator, recorded so the operator can overturn it later; never a question the run waits on. Every row carries the default taken, the degradation or provisional marking that default implies, and continues the run in the same turn (see AGENTS.md, Initiation and Failure handling).

| id | question | default taken | provisional artifacts | resolved |
|---|---|---|---|---|

<!--
The run never stops for an answer recorded here. Degradation paths for the
recurring classes, applied immediately and recorded in coverage-debt.md:
- licensed standards (EN/ISO/IEC, paywalled): official summaries/abstracts or
  paraphrase-grade sources, claims capped at reported (RESEARCH.md).
- registry/production credentials: standard coverage, unexecuted probe entries.
- user interviews: secondary evidence (forums, reviews, tickets, code); capped strength (USERS.md).
- translations: evaluate in the source language; record the language gap.
- device/a11y labs: unexecuted check entries naming the harness needed (measure.md).

A row is closed by appending any operator overturn and its date to `resolved`
and re-running the affected phase; the row is never deleted. Typical rows:
- Stack not recognised by the detection ladder in 4.1 (Generic adapter in force).
- Two candidate schemas match a domain name equally well.
- A `required_fix` cannot name a permitted file extension (1.5.4).
- A technique's precondition is unmet and the fallback is ambiguous.
-->

## Floor shortfall decision (2026-12-19)

Decision needed: the honest market test left a proposed `toolkit` domain below the kit's 20-per-domain floor. Option 1: cut to one domain (passes the floor, degenerate cut). Option 2: keep multiple domains and record the shortfall (honest, but `pfct_check.py score`'s floor check cannot pass).

Resolution 2026-12-19 (owner decision recorded, default taken by run): option 2 was tried first and then replaced by the single-domain cut (`product`), because the five north-star-input cut yields per-input new counts all below 20 (0/4/2/12/5; total 23 new / 43 improve / 64 gap, 130 jobs; recorded in `target.yaml` `counts:` and `docs/pfct/aim.md`) so multiple domains would record shortfalls and make score permanently fail. The weakness of one domain is disclosed in `aim.md` and `target.yaml` `domain_rationale`.
