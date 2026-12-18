# Run log

Append-only within a run. A re-run starts a new section headed `## Run <timestamp>` and does not delete prior sections (see RUNBOOK.md section 4).

Each run section records, in this order:

1. Phase start and end timestamps.
2. Every command that failed, with exit code and reason.
3. Every finding rejected at pre-verification, with its `verify_cmd` and the observed result.
4. Every degradation, with its reason and the affected lanes.
5. Every question written to `REQUESTS.md`, with the request ID.
6. Every coverage change, with the lane number.

## Run YYYY-MM-DDTHH-MM-SSZ

model:
routing:
prompts:
tokens: unmeasured (fill after Phase 10 validation)

<!-- Template for one run:

## Run 2026-12-10T19:00:00Z

model: <model id and endpoint, e.g. qwen3.6-35b-a3b via ollama>
routing: <tier A/B/C assignment for this run, e.g. A frontier, B/C local; escalation rule used>
prompts: <prose | compiled(<model-family>) from $KIT/dspy_spike/results/compiled_prompts.md>

### Phase 0
- start: 2026-12-10T19:00:00Z
- end: 2026-12-10T19:23:10Z
- check: pass (see _phases/00.done)
- failures: none
- rejected findings: none
- degradations: none
- requests: none
-->

## 2026-12-18 session 1 (pfct/2026-12-18T02-59-58Z)

- bootstrap: tree seeded, fingerprint a0e614c11ce4 recorded (pre-existing dirty: HANDOFF.md, uv.lock, .githooks/pre-commit, .vscode/settings.json), run opened on branch pfct/2026-12-18T02-59-58Z.
- intake complete: `intake` gate exits 0 (149 checks). Stack python-package-postgres-wheel (measured). Local Postgres 127.0.0.1:5432 read-only. Search lane native ok; ollama absent (no key).
- competitive landscape archived: 12 sources (5 classes: regulator, oss, repo, vendor_blog, press), extracts + sha256 + INDEX + registry under docs/research/sources/; landscape README and SYNTHESIS written; `research` gate exits 0 (320 checks). Selected competitors C-01 pgserver, C-02 embedded-postgres, C-03 pytest-postgresql, C-04 Testcontainers; PGlite evaluated, not selected.
- prior research inventoried: docs/research/backups-locale-move (its source archive is absent; claims are leads to re-verify). A SYNTHESIS.md was written for it from its README.
- references: docs/pfct/intake.yaml, docs/research/competitive-landscape/{README,SYNTHESIS}.md, docs/research/sources.yaml.
- next: step 1 architecture investigation (prompts/architecture.md) -> docs/pfct/architecture-inventory.yaml, diagrams/, architecture.html; then step 2 (catalog.md, target.yaml, aim.md).
- step 1 architecture investigation complete: docs/pfct/architecture-inventory.yaml (18 components, 6 flows, 3 stores, 6 diagrams, dimensioning for every component, dispositions all keep with evidence), diagrams as .mmd + rendered .svg (mmdc), and the self-contained dossier docs/pfct/architecture.html (6 inline SVGs, no external references). No dead component found; postgres_server is the god component and churn hotspot (22/105 commits, 2869 lines, get_server 157-line function). radon/lizard absent, so no cyclomatic numbers are claimed.
- step 2 begun: docs/pfct/catalog.md written for the product as it is: 22 jobs across 4 product domains (server, data, extensions, testing), each with trigger, done, documented status, affordances, planned check id and priority; feature entries for the main clusters; out-of-scope list (PyPI publication, musllinux, TLS build, split wheels) with reasons. Statuses are documented and code-read, not yet proven: checks are written in step 3. Next: target.yaml (domains, jobs with kinds and SOTA sources, benchmarks, edge, pain, architecture) then aim.md and the foundation review.
- research extended for the target: 8 more foundational sources archived (PostgreSQL auth-password, monitoring-stats, WAL configuration, server shutdown, collation; MCP specification; Prometheus exposition formats; Principles of Chaos Engineering), registry now 20 sources, `research` gate exits 0 (480 checks). These support the server-domain capability set (auth hardening, metrics export, WAL budgeting, graceful drain, collation safety, agentic MCP surface, fault injection).
- target.yaml started: schema-valid (validate --file exits 0). Server domain complete: 20 new capabilities (fault injection, Prometheus export, WAL budget advisor, graceful drain, auth-hardening advisor, collation-change detector, nondeterministic collation helper, MCP server, lock forensics, PITR drill, WAL archive integrity, incremental chain manager, socket isolation, multi-version clusters, start-failure forensics, config rollback, partial-init recovery) plus 3 improve jobs, each with an archived SOTA source. Registry at 26 sources, research gate 600 checks. Remaining: data, extensions and testing domains (20 new each), then aim.md and the foundation review.
- correction to the previous entry: the server domain has 20 new jobs only after J-SRV-21..23 were added; the first version had 17 new plus 3 improve, and the entry above overstated it. Data domain now has 20 new, 3 improve, 1 gap. Extensions and testing still open.
- research extended to 48 sources (PostgreSQL COPY, DECLARE, pg_dump, pg_restore, pg_checksums, amcheck, transaction isolation, explicit locking, row security, vacuuming, EXPLAIN, logging, logical decoding, partitioning, CREATE EXTENSION, pg_trgm, pg_stat_statements; pgvector, PostGIS, AGE, pg_cron, h3-pg project docs), research gate 1040 checks. Extensions domain aimed: 20 new capabilities plus 2 improve jobs, schema-valid.
- correction: the extensions domain reached 20 new jobs with J-EXT-22 (extension set manifest and reproduce); the entry above counted 20 one job early.
- testing domain aimed: 20 new capabilities plus 2 improve and 1 gap job; 8 more sources archived (pytest fixtures, pytest-xdist, Django testing, SQLAlchemy engines, Alembic, FastAPI testing, GitHub Actions workflow syntax, cibuildwheel), registry 56, research gate 1200 checks. target.yaml now has 92 jobs, schema-valid, with 20 new in every domain. aim.md written. Foundation review dispatched to a fresh subagent; it alone writes the foundation verdict in docs/pfct/review.yaml.
- foundation review returned `not yet` (docs/pfct/review.yaml, fresh subagent). Revision started: user evidence archived from the pgserver issue tracker (GitHub API; start failures on macOS 14 and unprivileged RHEL 9, vector extension not creating, Python 3.13 and port requests, one user thanking the project for circumventing sudo); pain.in_their_words now quotes a real user and marks the generalization as inference; J-SRV-22's benchmark source indentation fixed. Still open from the review: dedupe/reclassify padded `new` jobs, strengthen benchmarks, fix SOTA citations not contained in their extracts, deepen catalog (outcomes, importance/satisfaction, north star, positioning), rewrite aim.md as an aim, architecture boundaries for 20 new server capabilities, and populate used_in.
- foundation revision 2: 88 method-supporting passages added to 30 archived extracts (every quoted line verbatim from the stored markdown, verified); five more sources archived (PostGIS ST_IsValid, pytest-snapshot, pytest-socket, pytest-rerunfailures, h3-pg API) and five sota entries re-pointed at the source that actually contains the method (J-EXT-12, J-EXT-20, J-TST-15/16/18), with the composed parts of each method labelled as this run's design. Registry 61 sources, research gate 1391 checks. Heuristic audit: methods with weak extract support down from 49/80 to 28/80 before the source re-pointing; remaining ones are paraphrases to align next.
- foundation revision 3 (padding/reclassification): server domain - J-SRV-05 and J-SRV-19 reclassified improve (they ship), J-SRV-13 merged into J-DAT-03 (both were "prove a backup restores"), three replacements added (J-SRV-24 crash-recovery verdict, J-SRV-25 log incident timeline, J-SRV-26 enforced read-only exploration). Data domain - J-DAT-07/09/10/22/23 reclassified improve (parallel dump, checksums, amcheck, branching, copy_out ship), five replacements added (J-DAT-25 logical CDC consumer, J-DAT-26 warm standby, J-DAT-27 archive_command safety linter, J-DAT-28 recovery-target finder, J-DAT-29 vacuum-blocking transaction detector). Both domains still hold 20 new; target schema-valid.
- foundation revision 4 (rest of the padding tranche): extensions - J-EXT-21 merged into J-EXT-04, replacement J-EXT-23 (prune-mode audit) added. Testing - J-TST-05/06/07/08/09/19 reclassified improve (they ship as recipes/fixtures); J-TST-02 merged into J-TST-04; J-TST-21, J-TST-22 and J-TST-23 merged away (template clone into J-DAT-22, alembic downgrade into J-TST-08, snapshot loading into J-TST-21's surviving job); ten new replacements supported by eight new archived sources (Hypothesis, mutmut, SQLancer, pgTAP, freezegun, pytest-benchmark, pgbench, Faker): property tests, mutation score, SQL fuzzing with oracles, in-database assertions, frozen clocks, performance regression gate, load test, seeded fake data, RLS matrix, deterministic race test. All four domains >= 20 new; target schema-valid; registry 69 sources, research gate 1551 checks.
- foundation revision 5 (product management + architecture boundaries): catalog.md gains positioning, a north star with its metric tree, the business model (unvalidated), four assumptions with tests and consequences, segments, an inferred importance/satisfaction outcome table and explicit non-goals. aim.md rewritten as an aim (the desired end state, the edge, what better means, assumptions, non-goals) with the reviewer runbook demoted to a final section. target.yaml architecture gains a rule against new mega-functions and a new_capability_owners map (12 areas -> modules, runtime keeps lifecycle only). used_in stays empty by decision, recorded in the landscape note: this brief has no lanes to point at.
- foundation revision 6 (benchmarks): every generic "the current workaround" benchmark product name replaced with the concrete workaround it means, per domain (a shell script around pg_ctl and psql; psql and the PostgreSQL tools run by hand; psql plus each extension's documentation; a hand-written conftest.py). Zero generic benchmarks remain in target.yaml (105 jobs, schema-valid).
- foundation revision 7 (method/source alignment): 38 method-supporting passages appended where the stored markdown contained the method's vocabulary, 4 exact-token passages appended (freeze_time, benchmark, bt_index_check, create_engine), and 22 sota methods reworded to the source's own language with every composed part labelled as this run's design. Two tokens remain absent from their sources (pg_cron job_run_details line already quoted; h3_latlng_to_cell missing from the h3 API conversion) and are recorded, not forced. One YAML break (a colon inside a reworded scalar) was caught by the schema gate and fixed. target.yaml schema-valid; research gate 1593 checks.
- foundation revision 8 (review round 2 response, part 1): jobs reordered deterministically by domain then numeric id (J-DAT-25 had sat among testing jobs); close pairs annotated with distinct_from clauses in edge (J-SRV-03 vs J-SRV-18, J-DAT-17 vs J-DAT-25, J-TST-05 vs J-TST-20); sources.yaml gains cited_by per source computed from target citations (60 of 69 sources cited), so usage is traceable even though used_in stays lane-scoped and empty. Three YAML breaks from colons inside scalars were caught by the schema gate and fixed. Still open from round 2: benchmark products, 11 extract citations, catalog/target ID reconciliation, cleverness jobs, per-feature non-goals, testing owners and the postgres_server split plan, aim IFR.
- foundation revision 9 (review round 2, part 2 - extract citations): four more regulator sources archived (ALTER EXTENSION, pg_replication_slots view, SAVEPOINT, pg_locks view); token-bearing passages appended for ag_catalog, provider, postmaster.pid and cypher; five sota entries re-pointed to the page that documents the method (J-EXT-04, J-DAT-17, J-DAT-24, J-TST-05, J-SRV-12) and two reworded to drop vocabulary their source does not contain (J-SRV-22, J-EXT-22). Registry 73, research gate 1677 checks, target schema-valid.
