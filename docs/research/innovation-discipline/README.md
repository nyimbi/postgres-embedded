# Research: innovation discipline (how to generate, ground and judge new capabilities)

Date 2026-12-21. Question: how should a product-innovation loop generate candidates, ground them in prior art (including patents), assess novelty, resolve contradictions and select, with evidence of what actually improves outcomes?

## Framing

- Assumption inside the question: that "innovation" can be made a repeatable discipline rather than a burst of cleverness. Two readings: (a) a process to be followed, judged by its artifacts; (b) a capability of a model, judged by the quality of its ideas. This note takes (a) - the process - and uses the literature on (b) as evidence for what the process must guard against.
- What would count as an answer, written before searching: a method for each step of the loop (frame, generate, ground, assess, resolve, select, review, record) with a named failure mode it prevents, and at least one archived source per step.

## Plan

Sub-questions, each with its arXiv query (run 2026-12-21 against `export.arxiv.org/api/query`):

| # | Question | Query |
|---|---|---|
| Q1 | Which systematic invention methods have formal structure? | `all:"systematic innovation" OR all:"inventive problem solving"` |
| Q2 | How is novelty assessed against prior art? | `all:"novelty assessment"` |
| Q3 | What do LLMs do well and badly at idea generation? | `all:"large language models" AND all:"idea generation"` |
| Q4 | How are user needs elicited? | `all:"requirement elicitation"` |
| Q5 | How is ideation made transparent and trustworthy? | `all:"idea selection" OR all:"portfolio prioritization"` |
| Q6 | How is creativity evaluated? | `all:"creativity evaluation"` |

Inclusion: peer-reviewed-style preprints about methods for generating, assessing or evaluating ideas. Exclusion: domain papers that merely mention creativity (e.g. jazz improvisation), and generic ML papers.

## What was found

Eleven sources (all archived under `docs/research/sources/`, registry ids `src-paper-<arXiv id>`):

- **TRIZ-RAGNER** (2602.23656): TRIZ contradiction mining over patents with retrieval-augmented LLMs; rule-based systems struggle with semantic ambiguity and domain dependence. Supports the contradiction step and the patent grounding.
- **Novelty Reviewer** (2602.06054): a dataset of 102,021 official reviews over 37,899 ICLR/NeurIPS submissions; reviewer novelty judgements are inconsistent and depend on incomplete prior-work comparisons. Supports novelty assessment as the least reliable step.
- **Idea Novelty Checker** (2506.22026): literature-grounded novelty assessment for generated ideas; manual novelty review is labor-intensive and subjective.
- **Patent Novelty Assessment** (2501.06956): patent novelty assessment and claim generation; patents are prior art and their claims define the inventive aspect.
- **Agent Ideate** (2507.01717): product-idea generation from patents with LLM agents; patents hold technical knowledge that is hard to access.
- **TrustResearcher** (2510.20844): transparent, knowledge-grounded multi-agent ideation; black-box systems give no control to the researcher.
- **LLMs for Scientific Idea Generation survey** (2511.07448): ideation is open-ended and multi-objective (novelty together with soundness).
- **LiveIdeaBench** (2412.17596): evaluates divergent thinking with minimal context.
- **CreBench** (2511.13626): human-aligned creativity evaluation across idea, process and product.
- **Do LLMs Agree on Creativity Evaluation?** (2411.15560): cross-model agreement on AUT creativity judgements.
- **Requirement elicitation technique selection** (1709.08481): a methodology for choosing the elicitation technique per situation.

## Negative results

- No search returned a paper specifically about *patent prior-art archiving inside a product engineering loop*; the closest are the patent-novelty and Agent-Ideate papers.
- No paper measured "capabilities that are genuinely new to the market" as an outcome; the literature evaluates ideas and novelty, not market absence.
- The arXiv API was the only working search lane (the native web-search lane returned noise in this session, as recorded elsewhere in this run); patent databases (Google Patents, PatentsView) were not reachable without keys and are recorded as a gap.

## Search lanes

Native lane (RustXNG) used for general context and returned noise for these queries; the arXiv API (`export.arxiv.org/api/query`) was the working lane and is logged verbatim in the Plan table. Patent search lane: unavailable (no keyless API), recorded as a gap, not attempted silently.

## Citation discharge

**Claim: novelty judgements are the least reliable step of review.** Requirement: novelty assessment must be grounded in prior work (source: src-paper-2602.06054). Conditions: (1) reviewers judge novelty; (2) their prior-work comparisons are incomplete. Discharge: (1) holds, reviews are the measured object; (2) holds, the paper says judgements are inconsistent and dependent on incomplete comparisons. Derivation: automating prior-art retrieval and comparison raises the floor, while the human judgement stays. Stop: the paper studies scientific papers, not product capabilities.

**Claim: patents are prior art and their claims define the inventive aspect.** Requirement: a prior-art archive must include patents (source: src-paper-2501.06956). Conditions: (1) patents hold technical knowledge; (2) claims delimit it. Discharge: both hold in that paper's framing. Derivation: saving a patent means saving its claims and number, not only its title. Stop: nothing about how to search patents without an API.

## Depth review

- **Weakest claim:** that a disciplined loop improves outcomes. The literature studies idea quality and evaluation, not our loop's effect. What would change it: a measured before/after of candidate quality in this run.
- **What was not checked:** patent databases (no keyless access), full papers (abstracts only), and any non-arXiv venue.
- **What was fixed after review:** titles were repaired from the arXiv breadcrumb lines, and the Q4 query was re-run when the first returned irrelevant results.

## Decisions

- Use the arXiv API as the search lane and record every query verbatim.
- Keep every source archived with raw bytes and an extract that quotes its abstract.
- Treat novelty assessment as unreliable-by-default and design a prior-art step around it.
- Write the deliverable as a report for a reader (see `INNOVATION-REPORT.md`) and a knowledge product (`SYNTHESIS.md`).

## Rejected options

- Searching only general web engines: noisy, and no provenance.
- Reading full papers: only abstracts were fetched; the note says so instead of pretending.
- Citing patent databases without archiving them: forbidden - a citation you cannot re-read is a rumour.
