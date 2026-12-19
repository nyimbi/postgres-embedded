# src-paper-xiyansql

- title: XiYan-SQL: A Multi-Generator Ensemble Framework for Text-to-SQL (arXiv 2411.08599)
- publisher: Gao et al.
- url: https://arxiv.org/abs/2411.08599
- fetched: 2026-12-19
- sha256: cd50d42c34af94ff5fecab67574e7895da84cb1cbe05e08291bfb387d327c768
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: line selection from the stored markdown

> View PDF HTML (experimental)Abstract:To tackle the challenges of large language model performance in natural language to SQL tasks, we introduce XiYan-SQL, an innovative framework that employs a multi-generator ensemble strategy to improve candidate generation. We introduce M-Schema, a semi-structured schema representation method designed to enhance the understanding of database structures. To enhance the quality and diversity of generated candidate SQL queries, XiYan-SQL integrates the significant potential of in-context learning (ICL) with the precise control of supervised fine-tuning. On one hand, we propose a series of training strategies to fine-tune models to generate high-quality candidates with diverse preferences. On the other hand, we implement the ICL approach with an example selection method based on named entity recognition to prevent overemphasis on entities. The refiner optimizes each candidate by correcting logical or syntactical errors. To address the challenge of identifying the best candidate, we fine-tune a selection model to distinguish nuances of candidate SQL queries. The experimental results on multiple dialect datasets demonstrate the robustness of XiYan-SQL in addressing challenges across different scenarios. Overall, our proposed XiYan-SQL achieves the state-of-the-art execution accuracy of 75.63% on Bird benchmark, 89.65% on the Spider test set, 69.86% on SQL-Eval, 41.20% on NL2GQL. The proposed framework not only enhances the quality and diversity of SQL queries but also outperforms previous methods.

## Passage 2
- locator: line selection from the stored markdown

> Both individuals and organizations that work with arXivLabs have embraced and accepted our values of openness, community, excellence, and user data privacy. arXiv is committed to these values and only works with partners that adhere to them.

## Claim

XiYan-SQL ensembles multiple SQL generators to improve text-to-SQL accuracy.

## Stop

Abstract only.
