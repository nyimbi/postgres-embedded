<!-- docs-qa: ignore-file SLOP002 -->
# Disclosures

Append-only (see AGENTS.md, Re-runs). Written at Phase 7.

If the run discovered no live vulnerability, the body of this file is exactly:

    No live vulnerabilities were discovered during this run.

Otherwise, one block per live vulnerability, in the order found:

## <finding ID>

- **Description:** <what is exposed, and to whom>
- **Severity:** <P0 | P1> with the four axes
- **Suggested immediate action:** <the smallest change that closes it>
- **Date found:** <YYYY-MM-DD>
- **Status:** <open | mitigated | accepted>

<!--
Scope of this file: vulnerabilities that exist in the deployed instance right
now. Prospective weaknesses that would exist after a bad change belong in
findings.yaml, not here.

The agent does not exploit a vulnerability it finds. Do not paste a
working exploit, a credential, or a payload into this file; describe the defect
and the fix.
-->
