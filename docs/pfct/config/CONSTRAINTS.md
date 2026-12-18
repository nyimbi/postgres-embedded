# Constraints

Operator-supplied constraints for the PFCT run against this repository. The agent honours every constraint here as if it were a permission boundary.

Delete a row only if you are certain it does not apply. An empty file means "no constraints beyond the default rule set".

## Hard prohibitions

| id | Prohibition | Assertion | Expect |
|---|---|---|---|
| p-no-em-dash | No em dash (U+2014) in any artifact | `grep -rl $'\u2014' docs/pfct \|\| true` | empty |
| p-no-source-edits | No writes outside `docs/pfct/` | `git status --porcelain \| grep -v '^.. docs/pfct/' \| wc -l` | `0` |
| p-no-prod-writes | No mutating SQL | the connection is `transaction_read_only = on` for every session | `on` |

## Required patterns

| id | Constraint | Applies to |
|---|---|---|
| r-indent | Indentation is <tabs \| 2 spaces \| 4 spaces> | every code excerpt in a lane |
| r-language | Prose is <language> | every lane, `README.md`, `99-roadmap.md` |
| r-currency | Monetary values are quoted in <currency> | findings that cite cost |
| r-timezone | Timestamps are <UTC \| local offset> | `reviewed:`, evidence sessions |

## Verification commands

Commands the agent must run and record if you declare them. Anything you add here is attempted in Phase 1 and Phase 7.

```bash
# Example: forbid the word "seamless" in artifacts
# rg -n 'seamless' docs/pfct --glob '*.md' | wc -l    # expect 0
```

## Production access

- Production access: <available | unavailable>
- If unavailable, state it explicitly here so the run degrades by design rather than by accident:
  `production access is unavailable: <reason>`

## Notes

Anything else the agent must know about this repository that the code does not say. Keep it falsifiable; a constraint the agent cannot test is a preference, and preferences lose to measurements.
