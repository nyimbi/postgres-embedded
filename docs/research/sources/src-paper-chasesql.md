# src-paper-chasesql

- title: CHASE-SQL - Multi-Path Reasoning and Preference Optimized Candidate Selection in Text-to-SQL (arXiv 2410.01943)
- publisher: Pourreza et al.
- url: https://arxiv.org/abs/2410.01943
- fetched: 2026-12-19
- sha256: c4743e5bbe201f5396e4d41215ebcd2d20eb9cbc66491d9dfe12645706a170c5
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: line selection from the stored markdown

> View PDF HTML (experimental)Abstract:In tackling the challenges of large language model (LLM) performance for Text-to-SQL tasks, we introduce CHASE-SQL, a new framework that employs innovative strategies, using test-time compute in multi-agent modeling to improve candidate generation and selection. CHASE-SQL leverages LLMs' intrinsic knowledge to generate diverse and high-quality SQL candidates using different LLM generators with: (1) a divide-and-conquer method that decomposes complex queries into manageable sub-queries in a single LLM call; (2) chain-of-thought reasoning based on query execution plans, reflecting the steps a database engine takes during execution; and (3) a unique instance-aware synthetic example generation technique, which offers specific few-shot demonstrations tailored to test this http URL identify the best candidate, a selection agent is employed to rank the candidates through pairwise comparisons with a fine-tuned binary-candidates selection LLM. This selection approach has been demonstrated to be more robust over alternatives. The proposed generators-selector framework not only enhances the quality and diversity of SQL queries but also outperforms previous methods. Overall, our proposed CHASE-SQL achieves the state-of-the-art execution accuracy of 73.0% and 73.01% on the test set and development set of the notable BIRD Text-to-SQL dataset benchmark, rendering CHASE-SQL the top submission of the leaderboard (at the time of paper submission).

## Passage 2
- locator: line selection from the stored markdown

> Both individuals and organizations that work with arXivLabs have embraced and accepted our values of openness, community, excellence, and user data privacy. arXiv is committed to these values and only works with partners that adhere to them.

## Claim

CHASE-SQL generates multiple SQL candidates and selects among them with preference optimization, improving text-to-SQL accuracy.

## Stop

Abstract only.
