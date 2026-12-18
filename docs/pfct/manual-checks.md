# Manual checks

Every finding whose `verify_cmd` is `manual`, with what a human must check and the expected outcome (see AGENTS.md, Evidence). A finding with `verify_cmd: manual` that is missing here is a defect in the ledger.

| Finding | Severity | What to check | Expected outcome | Checked by | Date |
|---|---|---|---|---|---|

<!--
Reserve manual verification for things a command cannot decide:
- visual defects, contrast, focus order, motion
- correctness of a policy's intent rather than its presence
- third-party behaviour (DNS, CDN, certificate chain beyond the local store)
- whether a human process is actually followed

Anything mechanical belongs in `verify_cmd`, not here.
-->
