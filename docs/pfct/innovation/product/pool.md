# Innovation pool (product)

Normal-mode pool for `product` domain. Candidates are grounded in archived pain/gap findings and existing job ids.

| candidate | pain | lenses | evidence | kano | verdict |
|---|---|---|---|---|---|
| One-command pg_dump/pg_restore round-trip proof | P-1 J-DAT-03 | jtbd, kano | src-pg-dump.md F-LAND-07 | performance | kept - proves backup trust with existing CLI |
| PITR restore drill with target timestamp | P-1 J-DAT-04 | jtbd, inversion | src-pg-pitr.md F-LAND-06 | must-be | kept - restores confidence after operator error |
| Read-only psql wrapper for safe inspection | P-1 J-SRV-26 | jtbd, lead-users | src-pg-psql.md F-LAND-01 | performance | kept - safe exploration path |
| Vacuum/reindex maintenance wrapper | P-1 J-SRV-09 | jtbd, autopilot | src-pg-maintenance.md F-LAND-07 | performance | kept - common operator maintenance |
| Partial-init data dir refusal/reinit | P-1 J-SRV-20 | inversion, kano | src-pg-initdb.md F-LAND-08 | must-be | kept - prevents confusing startup |
| Connection cap with clear error | P-1 J-SRV-22 | jtbd, triz-contradiction | src-pg-config-setting.md F-LAND-08 | performance | rejected - useful but needs more proof and scope control |
| Post-restore verification probe | P-1 J-DAT-32 | inversion, jtbd | src-pg-pitr.md F-LAND-06 | must-be | kept - ensures restore target correctness |
| Extension manifest export/apply | P-1 J-EXT-22 | lead-users, jtbd | src-pg-extension.md F-LAND-01 | performance | rejected - helpful but overlaps package management risk |
| Log sweep/retention budget | P-1 J-SRV-25 | autopilot, kano | src-pg-logging.md F-LAND-08 | basic | rejected - low novelty and needs careful policy |
| WAL archive continuity check | P-1 J-DAT-33 | inversion, jtbd | src-pg-pitr.md F-LAND-06 | must-be | kept - detects broken backup chain |
| Supervise restart backoff/give-up | P-1 J-SRV-44 | autopilot, triz-contradiction | src-pg-restart-after-crash.md F-LAND-08 | performance | rejected - implementation exists but needs stronger proof |
| Bloat report recommendation | P-1 J-DAT-14 | lead-users, jtbd | src-pg-vacuum.md F-LAND-08 | performance | rejected - report only, action boundary unclear |
| Savepoint context manager | P-1 J-DAT-24 | jtbd, kano | src-psycopg-transactions.md F-LAND-01 | performance | rejected - convenience, not core differentiator |
| Migration row-count proof | P-1 J-DAT-19 | inversion, jtbd | src-pg-dump.md F-LAND-07 | performance | kept - verifies data moved intact |
| Config rollback on failed reconfigure | P-1 J-SRV-19 | inversion, kano | src-pg-config-setting.md F-LAND-08 | must-be | rejected - valuable but needs broader failure model |

- No candidate from triz-ifr: normal run kept focus on concrete operational pains; IFR noted but no separate candidate artifacted.
- No candidate from triz-trends: trends considered but no distinct candidate beyond existing roadmap items.
- No candidate from triz-resources: no standalone resource-only candidate; covered by existing jobs.
- No candidate from errc: no blue-ocean market canvas candidate; product scope is fixed.
- No candidate from wardley: no wardley-map candidate artifacted in this normal pass.
- No candidate from sit: no SIT-specific candidate artifacted; inversion/contradiction covered nearby.
- No candidate from analogy: no analogy candidate artifacted in this normal pass.
- No candidate from technology-push: no tech-push candidate beyond existing extension stack.
- No candidate from non-consumption: no non-consumption candidate artifacted; existing users are the target.
- No candidate from morphological: no morphological matrix artifacted in normal pass.
- No candidate from business-model: no business-model candidate; this is a library.
- No candidate from 10x: no 10x forcing-question candidate artifacted.
- No candidate from working-backwards: no PR/FAQ candidate artifacted in normal pass.
- No candidate from quality-attributes: quality attributes handled by existing jobs, no separate candidate.
- No candidate from six-paths: no six-paths market candidate; scope fixed.
- No candidate from constraints-waste: no separate waste candidate artifacted.
- No candidate from threat-model: threat model covered by auth/permissions jobs.
- No candidate from mechanism-design: no mechanism-design candidate; not a multi-agent market.
- No candidate from ck-theory: no C-K concept artifacted.
- No candidate from adoption: adoption handled by packaging/docs jobs.
- No candidate from triz-sufield: no su-field model artifacted.
- No candidate from vsm: no VSM candidate artifacted.
- No candidate from axiomatic-dsm: no DSM/axiomatic candidate artifacted.
