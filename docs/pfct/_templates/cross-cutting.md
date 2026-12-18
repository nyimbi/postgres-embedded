<!-- This file is the record of an answer, not a form. Read TASKING.md for the question this lane exists to answer, answer it, then let the sections carry the answer. -->
# Lane <NN>: <Title>

reviewed: <first session>..<last session>

## Method

<One paragraph: the technique from `LANES.md`, the commands run, the scope, the production session IDs cited, and any evidence source that was unavailable.>

## Scope and inventory (measured)

- <Count>: <n>. Command: `<command>`.
- <Count>: <n>. Command: `<command>`.

### Unit registry

The modules, components, and subcomponents this technique covers, enumerated from the Phase 0 dissection. One row per component, with paths.

| Module | Component | Subcomponent | Paths |
|---|---|---|---|
| <module name and kind> | <component> | <subcomponent> | <paths from the enumeration command> |

## Findings

| ID | Sev | Area | Finding (evidence) | Required fix (exact) | Done when (test/metric) |
|---|---|---|---|---|---|
| F<NN>-1 | P2 | <area> (exp:authenticated data:operational rev:trivially_reversible blast:domain) | <measured fact with file:line, command output, row count, or evidence ID>. | `<path/to/file.ext>` <what to change>. | `<runnable command>` exits 0 / prints `<expected>`. |

## Verification gates

```bash
<copy-pasteable commands that confirm the findings>
```

## Acceptance criteria

- [ ] <Runnable command or measurable outcome.>
- [ ] <Runnable command or measurable outcome.>

## <Technique-specific section 1>

<As specified in `LANES.md` for this lane.>

## <Technique-specific section 2>

<As specified in `LANES.md` for this lane.>

## Deepening pass

- F<NN>-1: <What the deepening pass read at which file:line, and what it confirmed, corrected, or deepened.>
- F<NN>-2: <...>
- F<NN>-3: <...>

## Self-review

- Re-read: <the sections you read again, and what you checked them against>
- Changed: <what you corrected after reading, at least one thing>
- Residual: <what is still weak and why>

If nothing changed, write `- Nothing changed because:` with the reason, and say what you read closely enough to justify it.

## Audit status

- Static inventory: <files and commands>.
- Production read-only counts captured in sessions: <session IDs>.
- Corrections made during review: <list or "none">.
- Deepened: <true | false, with reason>.
- No prod writes, no config changes, no source changes. This lane is prescriptive; it is not an implementation completion claim.

coverage: deep
signoff: {reviewed_by: pfct-agent, scope_agreed: <first session date>, deferred: [], deferred_reason: ""}
