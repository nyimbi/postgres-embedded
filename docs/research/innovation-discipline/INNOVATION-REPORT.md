# The Innovation Report: how to make newness a discipline instead of a mood

*Deep-research deliverable for the PFCT run on postgres-embedded. Eleven archived sources, every claim traceable to `docs/research/sources/`. Audit trail: `README.md`. Condensed knowledge product: `SYNTHESIS.md`. Date 2026-12-21.*

---

## 1. The scene that started this

A reviewer reads a target of a hundred-odd capabilities, opens six sources, and writes the same sentence for the third time: *clever, but where is the pain?* Another writes: *this is parity - the benchmark already does it.* Another: *one lens was used and called a search.*

Each sentence is a post-mortem of an innovation that looked fine when it was written. None was a lie. The ideas were real, specified, sourced, checked by machines - and still, one at a time, they were peeled away by a reader who asked the only question that matters: **is this actually new to the world, and does anyone hurt without it?**

That question is the subject of this report. Not "how do we have better ideas", but **how do we make the having, grounding and judging of ideas a discipline with artifacts that survive a hostile reader.**

## 2. The problem, stated fully

You are building a product. At some moment you decide what it should become next. That decision is an act of innovation, and it has four ways to fail:

1. **Parity dressed as novelty.** You build what the best competitor already has, call it new, and learn it is table stakes.
2. **Quota shaping.** You decide you need twenty new things, so you find twenty - by splitting one, renaming one, or counting a partial as a whole.
3. **The single lens.** You generate from the way you already think (your stack, your docs, your users' last complaint) and call the output a search.
4. **Novelty without prior art.** You assert that nobody does this, because you did not look - or looked only at the products you already knew.

The fourth is the most expensive, because it corrupts the other three: without prior art there is no way to tell novelty from ignorance. And it is exactly where the literature is most useful.

## 3. Why it is hard - what the evidence says

**Novelty judgement is the least reliable step in review.** The Novelty Reviewer paper (arXiv 2602.06054) builds a dataset from 102,021 official reviews of 37,899 ICLR and NeurIPS submissions and argues that novelty assessment is "arguably the most consequential yet least reliable step in peer review": reviewer judgements are inconsistent and depend on comparisons to prior work that are often incomplete [src-paper-2602.06054]. Read that as a warning about your own reviews: the sentence "this is not new" is itself an opinion unless the prior art is on the table.

**Automated ideation is multi-objective.** The creativity-centred survey of LLM scientific idea generation (arXiv 2511.07448) frames ideation as jointly satisfying novelty and soundness - open-ended and multi-objective, unlike ordinary reasoning or creative writing [src-paper-2511.07448]. A pipeline that optimises only novelty produces plausible nonsense; one that optimises only soundness produces competence.

**LLM judges disagree with each other.** "Do LLMs Agree on the Creativity Evaluation of Alternative Uses?" (arXiv 2411.15560) tests cross-model agreement on creativity scores and finds the question worth asking at all because earlier work mostly used a single model judging its own outputs [src-paper-2411.15560]. If two models disagree, one judge is not a measurement.

**Human-aligned evaluation needs more than an idea.** CreBench (arXiv 2511.13626) evaluates creativity across idea, process and product, because human-defined creativity is abstract and multimodal [src-paper-2511.13626]. LiveIdeaBench (arXiv 2412.17596) tests divergent thinking with minimal context, precisely because benchmarks that give rich context measure reading comprehension as much as ideation [src-paper-2412.17596].

**Structured invention methods are formal, and patents are their substrate.** TRIZ-RAGNER (arXiv 2602.23656) does TRIZ contradiction mining over patents with retrieval-augmented LLMs, noting that rule-based and classic-ML approaches struggle with semantic ambiguity and domain dependence [src-paper-2602.23656]. A contradiction - one parameter improves while another worsens - is the atomic form of a real design problem, and resolving it (rather than accepting the trade-off) is the inventive step.

**Patents are prior art with an authority no blog has.** The Patent Novelty Assessment work (arXiv 2501.06956) treats patents as the instrument that safeguards investment and defines invention through their claims [src-paper-2501.06956]. Agent Ideate (arXiv 2507.01717) mines patents for product ideas because patents hold technical knowledge that is otherwise hard to reach [src-paper-2507.01717]. **If you innovate, you must know and keep the patents.**

**Transparency is a feature.** TrustResearcher (arXiv 2510.20844) is a multi-agent ideation system built explicitly because black-box ideators leave researchers no control or trust [src-paper-2510.20844]. The reviewer who can trace the query, the source and the decision is the one who can accept the result.

**User needs are elicited by technique, not by vibes.** The requirement-elicitation methodology (arXiv 1709.08481) treats choosing the technique as its own decision, matched to the situation [src-paper-1709.08481].

## 4. The design space - every serious option

| Option | What it buys | What it costs | Verdict |
|---|---|---|---|
| A. LLM ideation alone | volume, fluency | homogenised, ungrounded, unjudgeable | rejected |
| B. Structured methods alone (TRIZ/SIT) | formal contradictions | no prior art, no evidence of pain | rejected |
| C. Prior-art-grounded generation | novelty against real products and patents | search access, archiving effort | **adopted, step 3** |
| D. Human-in-the-loop portfolio | judgement, accountability | slow, single-threaded | adopted as the selection and review steps |
| E. Adversarial review | finds padding | can never decide alone | **adopted, step 7** |
| F. Machine-checked artifacts | catches drift | cannot judge taste | **adopted, every step** |
| G. Patent mining | unique prior art and inspiration | API access, claims parsing | **adopted where patents are reachable; a recorded gap where not** |
| H. Judge-only novelty scores | cheap | disagree (see 3) | rejected as the deciding signal |

The combination chosen is **C + D + E + F, with G as far as the environment allows**. Each of the rejected ones is rejected for a reason visible in a source, not for taste.

## 5. The approach: an eight-step loop

1. **Frame.** One sentence of problem, its assumptions, two or three readings, one chosen, and what would count as an answer *before* looking.
2. **Generate across lenses.** Every candidate records the lens that produced it - TRIZ contradiction, Ideal Final Result, evolution trend, jobs/outcomes, Blue Ocean, Wardley, analogy, technology push, non-consumption, inversion, lead users, morphological analysis, Kano, 10x, working backwards. A lens that produced nothing is recorded as a negative result.
3. **Ground.** For each kept candidate: search products, standards and **patents**; save what you find with its source. A candidate without prior art stays a hypothesis, marked as one.
4. **Assess novelty.** Retrieved prior art first, judge second. The claim is "not found in the retrieved set", never "nobody does this".
5. **Resolve contradictions.** State the improving and worsening parameters and the resolution (separation in time, space, condition, or resource). An unresolved trade-off is an unfinished candidate.
6. **Select by opportunity.** Rank by importance x unserved, show the scores, and refuse round quotas: a domain at exactly the floor is a warning, an honest shortfall with a reason is acceptable.
7. **Adversary.** A fresh reviewer names padding, renames, duplicates and cleverness without evidence; each named one is replaced or removed.
8. **Record.** The pool is contemporaneous and machine-checked; the target is the committed subset; the owner's corrections become lessons.

## 6. Prior art in practice - knowing and saving patents

A patent is saved as a record, not a link:

- **number and jurisdiction** (US11044554B2, EP1234567A1),
- **title, assignee, filing and priority dates**,
- **claims** (the independent ones at least), because the claims define the inventive aspect [src-paper-2501.06956],
- **the abstract** and one quoted passage per claim,
- **where it was found** (query, database, date) and the raw bytes with their hash.

Where the archive lives: `docs/research/patents/<number>.md` beside the source registry, cited by number like any other source. Where patents cannot be fetched (no keyless API in this environment - recorded as a gap), the record says so and the candidate says "prior art not searched" rather than "novel".

The discipline: **a candidate is "new" only relative to the prior art actually retrieved**, and the retrieval is part of the artifact.

## 7. Outcomes - what this buys, measured where possible

- **Fewer padding failures.** The adversary step exists because reviewers found padding in every round of this very run; the record of that is the run log.
- **Defensible novelty.** Every "new" carries the retrieved prior art and the query that found (or failed to find) it.
- **Auditable pools.** Candidate, lens, fate and reason are written once, not reconstructed - the run's own reconstruction is cited in `catalog.md` as the weak form.
- **Better selection.** Opportunity-weighted ranking instead of counts.
- **An honest floor.** If a product has fewer than twenty genuinely new capabilities in a domain, the record says so - which this run had to do.

What it does **not** buy: proof of market absence (search access is the limit), agreement between judges (they disagree), or taste.

## 8. What remains uncertain

Whether the loop improves outcomes measurably - the literature evaluates ideas, not loops - and whether patent grounding increases or narrows diversity. Both are open, and both would be answered by a measured before/after on this run's own pools.
