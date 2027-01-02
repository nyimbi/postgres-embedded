# Innovation narrative (product)

**Provenance:** reconstructed 2027-01-02

## Method
Normal-mode innovation pass for the single `product` domain. Used the normal lens set (JTBD, lead-users, TRIZ contradiction, autopilot, inversion, Kano) against archived pain/gap evidence in `docs/pfct/target.yaml` and `docs/research/findings.yaml`. Candidates were kept only when grounded in an existing job pain and archived source.

## Process
Reviewed target jobs/outcomes and gap-audit backlog, generated candidate improvements, classified by Kano, and marked each as kept/rejected with a reason. No assumption-only candidates were recorded.

## Analysis
Most high-value candidates clustered around restore trust (backup/PITR/verification), safe operation (read-only psql, partial-init refusal, config rollback), and maintenance visibility (vacuum, WAL continuity, log sweep). Novelty was limited; preference went to operational proof over feature breadth.

## Options considered
- Focus on new extension surface vs operational trust: chose operational trust.
- Automate more supervisor/log behavior vs explicit operator reports: mixed, kept only where evidence-backed.
- Broad schema/data generation vs minimal migration proof: kept migration proof, rejected convenience-only items.

## Considerations
Evidence is uneven (F-LAND-08 unresolved). Some candidates overlap existing jobs; rejected items note scope/proof risk. This is a normal-mode pool, not a deep 40-candidate run.

## Outcomes
**Pool:** 15 candidates, 8 kept, 7 rejected, 0 assumptions

Kept candidates map to: J-DAT-03, J-DAT-04, J-SRV-26, J-SRV-09, J-SRV-20, J-DAT-32, J-DAT-33, J-DAT-19.

## Discussion
The pool supports the current finish pass: prioritize backup/restore/verification and safe admin flows that already have partial code and tests in this branch. It deliberately avoids claiming novelty where the benchmark already does the job. Rejected items remain backlog candidates if stronger evidence or a clearer operator need appears, and they should be re-evaluated when the missing invariants and job proofs are implemented.

## Diagram
```mermaid
flowchart TD
  A[Pain/jobs] --> B[Normal lenses]
  B --> C[15 candidates]
  C --> D[8 kept]
  C --> E[7 rejected]
  D --> F[Backup/restore trust]
  D --> G[Safe operations]
```
