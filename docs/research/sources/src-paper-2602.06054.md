# src-paper-2602.06054

- title: Novelty Reviewer: A Large-Scale Dataset and Model for Reviewer-Aligned Novelty Assessment
- publisher: the authors
- url: https://arxiv.org/abs/2602.06054
- fetched: 2026-12-21
- sha256: 33ff033ac736899c317120f0bf6aa061094ee669f10466e37aa0fd3ae5f06979
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: abstract paragraph selected from the stored markdown

> View PDF HTML (experimental)Abstract:Assessing novelty in AI research is arguably the most consequential yet least reliable step in peer review. Reviewer judgments of novelty remain inconsistent and dependent on comparisons to prior work that are often incomplete. We release a large-scale Novelty Reviewer Dataset built from 102,021 official reviews of 37,899 ICLR and NeurIPS submissions (2022-2025). For each submission, it provides the reviewers' novelty statements, a paper-level novelty assessment, and a novelty score on a four-point scale. On top of this dataset, we build Novelty Reviewer, a literature-aware framework that learns how reviewers judge novelty and grounds these judgments in semantic comparisons to existing research. We fine-tune a large language model on the dataset to capture reviewer-aligned novelty evaluation behavior. Given a manuscript, the framework extracts structured representations of its ideas, methods, and claims; retrieves semantically related papers; and constructs a knowledge graph that enables concept-level comparison to prior work. Based on the retrieved evidence, the model produces calibrated novelty scores alongside human-like explanatory assessments, reducing overestimation and improving consistency relative to existing approaches. Furthermore, we analyze different LLMs' abilities to assess originality and detect potential conceptual plagiarism. We publicly release the dataset, the model, and the code with documentation to support research on automated novelty assessment and peer review.

## Passage 2
- locator: abstract paragraph selected from the stored markdown

> Both individuals and organizations that work with arXivLabs have embraced and accepted our values of openness, community, excellence, and user data privacy. arXiv is committed to these values and only works with partners that adhere to them.

## Claim

See the claims ledger (docs/research/findings.yaml) for what this source supports.

## Stop

Abstract only: the methods' details are in the papers.
