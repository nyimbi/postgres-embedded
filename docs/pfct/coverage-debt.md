# Coverage debt

| Lane | Domains | Coverage | Reason | Owed |
|---|---|---|---|---|
| intake | market | standard | no archived adoption, user-pain or labour-cost figures; competitors ranked by the four axes | user-evidence and adoption research pass; no operator input needed |

<!--
Accumulates across runs (see AGENTS.md, Re-runs). An entry is never deleted. When a
re-run reaches deep or standard coverage for the same lane, append
`resolved: <date>` to the entry's Owed cell instead of removing the row.

Sources of entries:
- a degradable precondition failure at intake (RUNBOOK.md section 1)
- a lane batched or assigned inventory-only at Phase 3 (LANES.md)
- a technique precondition failure (for example, no SSH for lane 15; TECHNIQUES.md)
- production evidence unavailable for a lane (Phase 2 degradation; VERIFY.md)
-->
| baseline | client ergonomics | standard | `test_psql_has_line_editing` fails: the wheel's psql is built `--without-readline` (pgbuild/Makefile:132) and `otool` cannot run on this host | enable readline in the build, or assert the absence with a documented reason; a plan item |
