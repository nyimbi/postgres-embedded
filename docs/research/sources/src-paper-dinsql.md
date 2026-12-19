# src-paper-dinsql

- title: DIN-SQL - Decomposed In-Context Learning of Text-to-SQL with Self-Correction (arXiv 2304.11015)
- publisher: Pourreza and Rafiei
- url: https://arxiv.org/abs/2304.11015
- fetched: 2026-12-19
- sha256: 1e322a6be62bc1a11c5bec5fc3972696a5a9a8ce3d5bb1b54f6387c162bc3738
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: line selection from the stored markdown

> View PDF HTML (experimental)Abstract:There is currently a significant gap between the performance of fine-tuned models and prompting approaches using Large Language Models (LLMs) on the challenging task of text-to-SQL, as evaluated on datasets such as Spider. To improve the performance of LLMs in the reasoning process, we study how decomposing the task into smaller sub-tasks can be effective. In particular, we show that breaking down the generation problem into sub-problems and feeding the solutions of those sub-problems into LLMs can be an effective approach for significantly improving their performance. Our experiments with three LLMs show that this approach consistently improves their simple few-shot performance by roughly 10%, pushing the accuracy of LLMs towards SOTA or surpassing it. On the holdout test set of Spider, the SOTA, in terms of execution accuracy, was 79.9 and the new SOTA at the time of this writing using our approach is 85.3. Our approach with in-context learning beats many heavily fine-tuned models by at least 5%. Additionally, when evaluated on the BIRD benchmark, our approach achieved an execution accuracy of 55.9%, setting a new SOTA on its holdout test set.

## Passage 2
- locator: line selection from the stored markdown

> Both individuals and organizations that work with arXivLabs have embraced and accepted our values of openness, community, excellence, and user data privacy. arXiv is committed to these values and only works with partners that adhere to them.

## Claim

Text-to-SQL is decomposed into sub-problems with self-correction, improving accuracy over one-shot generation.

## Stop

Abstract only: the evaluation details are in the paper.
