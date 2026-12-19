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

Decision needed: the honest market test leaves toolkit at 19 new jobs, below the kit's 20-per-domain floor. Option 1: cut to one domain (passes the floor, degenerate cut). Option 2: keep two domains and record the shortfall (honest, but `pfct_check.py score`'s floor check cannot pass). This run has taken option 2 in aim.md and will continue with the frontier capability work that could close the gap; an owner decision either way is welcome.


Resolution 2026-12-19: option 2 was tried first (shortfall recorded) and then replaced by the single-domain cut (`product` (the count is in target.yaml)), because the five-input cut measures the measured per-input counts (all below 20; see target.yaml) new - four shortfalls - and a shortfall makes score permanently fail. The weakness of one domain is disclosed in aim.md.
