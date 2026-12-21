# Synthesis: innovation discipline

Audit trail: `README.md`. Captivating long form: `INNOVATION-REPORT.md`. Claims: `docs/research/findings.yaml`. Date 2026-12-21.

## Executive synthesis

Innovation in a product loop fails in four measurable ways: parity ideas are counted as new, pools are shaped to a quota, one lens is used and called a search, and novelty is asserted without prior art. The archived literature addresses each: TRIZ-style contradiction mining structures generation and patent analysis (TRIZ-RAGNER), literature-grounded checkers assess novelty against prior work (Idea Novelty Checker), reviewers' novelty judgements are the least reliable step precisely because their prior-work comparison is incomplete (Novelty Reviewer, 102k reviews), patent claims are prior art that can seed product ideas (Patent Novelty Assessment, Agent Ideate), and LLM creativity evaluations disagree enough that no single judge can be trusted (Do LLMs Agree..., CreBench, LiveIdeaBench). The discipline that follows is: generate across named lenses, ground every candidate in prior art including patents, assess novelty with retrieval before judgement, resolve contradictions instead of trading them off, select by measured opportunity, and let an adversarial reviewer name padding - with each step leaving an artifact a machine can check.

## Problem framing

The question is how to make the generation and judging of new capabilities repeatable and auditable. The object is a candidate capability - an idea - and the operations are: produce it, decide whether the market already has it, decide whether it is distinct from its nearest sibling, attach the best known method, and rank it. The failure modes are the operations done in the wrong order (novelty after selection), done with one lens, or skipped and attested instead.

## Historical context and evolution

The sources show a shift from rule-based invention aids to retrieval-augmented and agentic ones: TRIZ-RAGNER says existing contradiction-mining approaches rely on rule-based systems or traditional ML and struggle with semantic ambiguity; Agent Ideate turns patents into product concepts with agents; TrustResearcher makes the ideation pipeline transparent because black-box systems give researchers no control. Evaluation moved alongside: from single-model judging to cross-model agreement studies and human-aligned benchmarks.

## Theoretical underpinnings

Innovation is a search under uncertainty with two coupled objectives - novelty and soundness (the survey: ideation is open-ended and multi-objective). Formally, a candidate `c` has a value `V(c) = novelty(c) x soundness(c) x opportunity(c)` and the pool is a set `P` from which a target `T ⊂ P` is chosen; the failure of quota shaping is maximising `|T|` instead of `V(T)`, and the failure of ungrounded novelty is estimating `novelty(c) > 0` without a retrieval step over prior art `A`, i.e. a claim `c ∉ A` asserted rather than searched. The prior-art step is the only one that turns the claim into evidence: `c ∉ retrieved(A)` with a recorded query. Since LLM judges disagree (measured in the agreement paper), `judge(c)` is a noisy estimate and the design must prefer retrieval evidence to judge opinion: `weight(retrieval) >= weight(judge)`.

## SOTA synthesis

Per step, the current best documented method: generation from structured lenses with contradiction mining (TRIZ-RAGNER); grounding in prior art with a literature-grounded checker (Idea Novelty Checker) and patent claims (Patent Novelty Assessment); idea expansion from patents (Agent Ideate); transparent multi-agent orchestration (TrustResearcher); evaluation with human-aligned benchmarks (CreBench, LiveIdeaBench) rather than a single LLM judge; and technique selection for user research from the situation (requirement elicitation methodology).

## Contested and open questions

- Can novelty be assessed automatically at all, or only assisted? The Novelty Reviewer dataset shows human judgements are inconsistent, which does not prove a model is better.
- Do LLM judges converge with humans? The agreement study is sceptical; CreBench claims alignment on its benchmark.
- Does grounding in patents increase or narrow idea diversity? Agent Ideate shows feasibility, not diversity.
- What is the right unit of opportunity: a user pain, a market absence, or a benchmark gap?
- No source measures market absence as an outcome: open.

## Implications for design

- Every candidate carries: lens, pain and source, prior art (products and patents), nearest sibling and the separating step, the SOTA method and its source, and a fate with reason.
- Novelty is assessed by retrieved prior art before any judge; a model may propose, but retrieval discharges.
- Patents are saved with their number, title and claims, under a patents archive, and cited by number.
- Pools are contemporaneous and machine-checked; an adversarial reviewer names padding.
- Selection ranks by opportunity (importance x unserved), not by count, and a domain at exactly the floor is a warning.

## Gaps and next research

Patent search without keys (Google Patents, PatentsView, EPO OPS), full-paper reading, a measured test of the loop's effect on candidate quality, and any evidence on idea diversity under patent grounding.
