<!-- This file is the record of an answer, not a form. Read TASKING.md for the question this lane exists to answer, answer it, then let the sections carry the answer. -->
# Lane <NN>: <Domain> (<path>)

reviewed: <first session>..<last session>. Method: static code review, schema audit, and prod read-only DB audit. No prod writes, no config changes, no source changes.

## Scope and inventory (measured)

- API surface: `N` route files under `<path>/**/route.ts`, of which `M` export a mutating handler. Command: `<command>`.
- UI surface: `P` pages, `C` components. Command: `<command>`.
- DB schema: `<schema>` with `T` tables. Source: <production | migrations>.
- Security posture (static, measured): <table of controls and coverage>.

### Unit registry

The enumerated units this lane is accountable for, from the Phase 0 dissection (`DISSECTION.md`, Unit taxonomy): every module, component, and subcomponent the lane works against, one row per component, with the paths that implement it. Every file in the file-by-file table belongs to a row here; a file in no row is an unassigned unit and belongs in the inventory's unassigned list instead.

| Module | Component | Subcomponent | Paths |
|---|---|---|---|
| <module name and kind> | <component> | <subcomponent> | <paths from the enumeration command> |

## SOTA baseline (prescriptive)

Twenty domain requirements, from the four enumerations in `CAPABILITY.md`. A state-of-the-art <discipline> must provide:

<!-- Domain capability only. The sixteen hygiene and management clusters live in
capability-model.yaml at platform level and are not counted here. -->

1. <Requirement>
2. <Requirement>
3. <Requirement>
4. <Requirement>
5. <Requirement>
6. <Requirement>
7. <Requirement>
8. <Requirement>
9. <Requirement>
10. <Requirement>
11. <Requirement>
12. <Requirement>
13. <Requirement>
14. <Requirement>
15. <Requirement>
16. <Requirement>
17. <Requirement>
18. <Requirement>
19. <Requirement>
20. <Requirement>

## Prod read-only evidence (<session IDs>)

| Table | Rows | Latest | Last 30d | Source (top) | Reading |
|---|---:|---|---:|---|---|

## Quality bar

Seven properties, from `QUALITY.md`. Every Measured cell carries a number or a command, never an adjective. `leading` can be `pass` only when a `benchmarks.yaml` row exists and wins.

| Property | Threshold | Measured | Verdict |
|---|---|---|---|
| state of the art | maturity >= medium-high against a T1 requirement | <source tier and the gap against it> | <pass/fail/unproven> |
| leading | platform value better than every competitor on `<axis>` (`<direction>`), margin > noise | <value> vs <competitor values>, row <BM-id> | <pass/fail/unproven> |
| stable | no unexplained change in 30 days | <oldest and newest evidence timestamps> | <pass/fail/unproven> |
| reliable | p95 <= <threshold> ms, error budget <= <threshold> | <measured p95 and error rate> | <pass/fail/unproven> |
| robust | timeout on every call, 0 swallowed errors, idempotent mutations | <counts from lane 12 and the timeout audit> | <pass/fail/unproven> |
| ergonomic | <= <n> interactions per core job, keyboard path complete | <interaction counts per job from `quality.yaml`> | <pass/fail/unproven> |
| beautiful | 0 hardcoded colours, AA contrast, 4 states per surface | <counts from lane 19 and the token census> | <pass/fail/unproven> |

A `fail` here is a capability gap and must appear in the gap analysis with a capability key. A `pass` on `leading` without a benchmark is downgraded to `unproven` by `pfct_check.py quality`.

## UI/UX analysis

Per-domain interface analysis (`USERS.md` segments and jobs): surfaces, task flows, states, ergonomics and intuitiveness, accommodations, internationalization, WCAG 2.2 AA, CSS/design-token consistency, and reporting surfaces (composition, editing, scheduling, distribution) where this domain produces reports. Every row carries evidence: a rendered check, a token census command, or a state inventory count. A domain with no UI surface states that with its zero-count command instead of omitting the section.

| Area | Surface or job | Measured state | Verdict |
|---|---|---|---|
| Task flow | <core job entry to completion> | <interactions counted, keyboard path tested or not> | <pass/fail/unproven> |
| States | <loading, empty, error, success, partial per surface> | <state matrix counts> | <pass/fail/unproven> |
| WCAG 2.2 AA | <contrast, focus, target size, motion, semantics> | <ratios and counts, tool named> | <pass/fail/unproven> |
| Internationalization | <string externalization, locales, RTL, formats> | <hardcoded string count and command> | <pass/fail/unproven> |
| CSS consistency | <tokens, spacing scale, typography> | <hardcoded value counts and command> | <pass/fail/unproven> |
| Reporting | <composition, editing, scheduling, distribution, access audit> | <per reporting surface, or "none: no reporting surface" with evidence> | <pass/fail/unproven> |

## Theoretical underpinnings

The formal models that govern this domain, and how far the implementation conforms. One row per component or subcomponent: the theory with its archived source, stated mathematically where the theory admits it (invariant, bound, complexity class, probability, cost identity, worked instance) or with the reason it does not formalise, what the code actually does, and a conformance verdict. A component with no applicable theory says so and names the empirical standard it is judged by instead.

| Component | Theoretical claim | Implemented | Conformance |
|---|---|---|---|
| <component> | <invariant or bound, with archived source id> | <measured behaviour with file:line or command> | <conforms / partial / diverges, and which finding tracks a divergence> |

## Architecture and control flow

Two diagrams minimum, as mermaid source, each rendered to a committed SVG artifact at `docs/pfct/diagrams/<NN>-<name>-architecture.svg` and `<NN>-<name>-control-flow.svg` (rendering commands in `DISSECTION.md`, Diagrams). Update the SVG in the same change as the mermaid source; a stale SVG is a wrong diagram, which is worse than none.

```mermaid
graph TD
  A[<component>] --> B[<dependency>]
```

```mermaid
sequenceDiagram
  participant A
  participant B
  A->>B: <request>
  B-->>A: <response>
```

### Integration

| Component | Direction | Contract | Evidence |
|---|---|---|---|
| <other component> | <inbound / outbound> | <interface, payload, failure behaviour, idempotency> | <file:line or consumer> |

## Findings (excruciating, prescriptive)

| ID | Sev | Area | Finding (evidence) | Required fix (exact) | Done when (test/metric) |
|---|---|---|---|---|---|
| F<NN>-1 | P2 | <area> (exp:authenticated data:operational rev:trivially_reversible blast:domain) | <measured fact with file:line, command output, row count, or evidence ID>. No adjectives. | `<path/to/file.ext>` <what to change>. | `<runnable command>` exits 0 / prints `<expected>`. |

## Prescriptive target architecture

### Security contract (apply to all `<path>/**`)

<Stages every unit must take, in order, with the idiom for each.>

### Required migrations

<Schema-qualified DDL the target state needs. Object names only; no code.>

### SLOs

| Indicator | Target | Measurement |
|---|---|---|

## Verification gates

```bash
<copy-pasteable commands that confirm the findings>
```

Required tests: <list of test files or test names the fix must add.>

## Acceptance criteria (release-blocking)

- [ ] <Runnable command or measurable outcome.>
- [ ] <Runnable command or measurable outcome.>

## Immediate execution order

1. <Ordered, dependency-ordered step.>
2. <Ordered, dependency-ordered step.>

## Deep capability research

### Method

<One paragraph: sources used (T1/T2/T3 per `RESEARCH.md`), search availability, enumeration method (section 10.2), and the four-way existence test.>

### Existing capability inventory

| Capability | Routes / artefacts | Tables | Live data | Existence | Maturity |
|---|---|---|---|---|---|

### SOTA capability research

<One numbered item per component, each stating the requirement and the platform's verdict in the same item.>


### Gap analysis

#### 1. <Gap name>

**Current:** <measured present state, with numbers.>

**Gap:** <the missing thing and its consequence.>

**New capability:** A <buildable artefact> at `<path/to/artefact.ext>`.

**capability:** <prefix>.<name>

**Link:** F20-1.

<!--
The three counted lines above sit at column 0 on purpose. The 9.6 check anchors
them with ^, so a leading "- " makes the count zero and silently disables the
test. Replace F20-1 with the lane's own finding ID and keep one triplet per gap.
-->

### Capability maturity assessment

| Capability | Maturity | Priority |
|---|---|---|

Maturity bands: Absent, Not used, Low, Medium, Medium-high, Fragmented, Mature.
Priority values: Maintain, Enhance, Fix now, Build now, Consolidate now.

### Prioritized new capability backlog

Tier 1 (foundational and safety-critical):

| # | Capability | Justification | Existing partial | Effort |
|---|---|---|---|---|
| 1 | **<Capability name>** | <why, citing a finding ID> | <what exists today> | Low |

Tier 2 (domain-specific):

| # | Capability | Justification | Existing partial | Effort |
|---|---|---|---|---|

Tier 3 (specialized):

| # | Capability | Justification | Existing partial | Effort |
|---|---|---|---|---|

### Capability gap summary

<One paragraph stating the verdict honestly.>

### Recommended implementation sequence

1. <Ordered by dependency and risk.>
2. <Ordered by dependency and risk.>

### Innovation analysis

Run every lens in `prompts/innovation.md`, one researcher per lens, against this domain's research. Every lens generates; none only cuts. Record the whole pool as one table: at least 40 candidates, at least 20 kept (floors, not caps). A candidate the evidence check turns away is recorded as rejected with its reason and replaced by generating more. A lens that found nothing gets a line `- No candidate from <lens>: <what was searched and why nothing survived>`. Merge candidates several lenses reached and keep every lens on the row.

<One paragraph: the sharpest pain from 00-users.yaml, its TRIZ contradiction and resolution, and the Ideal Final Result.>

| Candidate | Pain | Lenses | Evidence | Kano | Verdict |
|---|---|---|---|---|---|
| <What it is> | <P-n or J-n from 00-users.yaml> | <Every lens that produced it> | <src-, F- or finding ids; the workaround observed> | <must-be, performance or delighter> | <kept; rejected because ...; or assumption: how it will be tested> |

### AI-native analysis

Per component and subcomponent: where intelligence embeds, which job or pain it serves (cite the `00-users.yaml` id), its token and context economics (what context is assembled, which model tier answers first, escalation rule, cache and batch strategy, cost per interaction), and its guardrails (evaluation set, human approval point, fallback when the model is wrong or unavailable, data boundary: local-first for personal data). Deterministic mechanisms stay deterministic: name the components where a rule, a query, or a transaction is the right answer and no model is embedded, with the reason. A component with no credible intelligence surface says so; the table still carries its row.

| Component | Intelligence embedded | User value (job/pain id) | Token and context strategy | Guardrail and evaluation | Verdict |
|---|---|---|---|---|---|
| <component> | <prediction, extraction, generation, retrieval, or agent action> | <J-n / P-n from 00-users.yaml> | <context assembled, model tier and routing, token budget, caching> | <eval set, approval point, fallback, data boundary> | <embed / pilot / defer with reason / deterministic instead> |

## File-by-file analysis

files_in_scope: <count of source files in this lane's scope, from the enumeration command>

Every file in scope is read and dispositioned. One row per file: correct, optimize, improve, enhance, or no change, with the evidence that decided it. A file with no row is a file nobody analyzed, whatever the lane claims elsewhere.

| Path | Component | Disposition | Evidence |
|---|---|---|---|
| `<path/to/file.ext>` | <component from the unit registry> | <correct / optimize / improve / enhance / no change> | <line, command output, or measurement> |

## Deepening pass

<Record the deepening pass (`VERIFY.md`): the three highest-severity findings plus every P0 plus one drawn at random, each read at file:line with one hop into its callees, and what each read confirmed, corrected, or deepened.>

## Self-review

- Re-read: <the sections you read again, and what you checked them against>
- Changed: <what you corrected after reading, at least one thing>
- Residual: <what is still weak and why>

If nothing changed, write `- Nothing changed because:` with the reason, and say what you read closely enough to justify it.

## Audit status

- Static inventory: <files and commands>.
- Prod read-only counts captured in sessions: <session IDs>.
- Corrections made during review: <list or "none">.
- Deepened: <true | false, with reason>.
- No prod writes, no config changes, no source changes. This lane is prescriptive; it is not an implementation completion claim.

coverage: deep
signoff: {reviewed_by: pfct-agent, scope_agreed: <first session date>, deferred: [], deferred_reason: ""}
