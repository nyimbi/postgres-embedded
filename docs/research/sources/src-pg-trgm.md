# src-pg-trgm

- title: PostgreSQL documentation: pg_trgm
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/pgtrgm.html
- fetched: 2026-12-18
- sha256: 1bb60599406778cddf7a6296edd6a840e67060ade75701cf717cfc9969ac67f4
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'trigram' selected from the stored markdown (passage 1)"

> This will return all values in the text column for which there is a continuous extent in the corresponding ordered trigram set that is sufficiently similar to the trigram set of * word*, sorted from best match to worst. The index will be used to make this a fast operation even over very large data sets.

## Passage 2
- locator: "keyword 'trigram' selected from the stored markdown (passage 2)"

> The index search works by extracting trigrams from the regular expression and then looking these up in the index. The more trigrams that can be extracted from the regular expression, the more effective the index search is. Unlike B-tree based searches, the search string need not be left-anchored.

## Claim

pg_trgm measures text similarity by trigrams and supports GIN/GiST indexes for fast similarity and LIKE search.

## Stop

Nothing about application-level fuzzy ranking.
