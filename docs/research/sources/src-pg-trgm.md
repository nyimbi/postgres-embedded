# src-pg-trgm
- title: PostgreSQL documentation: pg_trgm
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/pgtrgm.html
- fetched: 2026-12-18
- sha256: 1bb60599406778cddf7a6296edd6a840e67060ade75701cf717cfc9969ac67f4
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'This will return all values in the text ' in the stored markdown"
- locator: "passage starting 'This will return all values in the text ' in the stored markdown"
- locator: "passage starting 'This will return all values in the text ' in the stored markdown"
- locator: "passage starting 'This will return all values in the text ' in the stored markdown"
- locator: "passage starting 'This will return all values in the text ' in the stored markdown"
- locator: "passage starting 'This will return all values in the text ' in the stored markdown"

## Passage 1
- locator: "passage starting 'This will return all values in the text ' in the stored markdown"

> This will return all values in the text column for which there is a continuous extent in the corresponding ordered trigram set that is sufficiently similar to the trigram set of * word*, sorted from best match to worst. The index will be used to make this a fast operation even over very large data sets.

## Passage 2
- locator: "passage starting 'The index search works by extracting tri' in the stored markdown"

> The index search works by extracting trigrams from the regular expression and then looking these up in the index. The more trigrams that can be extracted from the regular expression, the more effective the index search is. Unlike B-tree based searches, the search string need not be left-anchored.

## Passage 3
- locator: "passage starting 'module provides GiST and GIN index opera' in the stored markdown"

> module provides GiST and GIN index operator classes that allow you to create an index over a text column for the purpose of very fast similarity searches. These index types support the above-described similarity operators, and additionally support trigram-based index searches for `LIKE`

## Passage 4
- locator: "passage starting 'module provides functions and operators ' in the stored markdown"

> module provides functions and operators for determining the similarity of alphanumeric text based on trigram matching, as well as index operator classes that support fast searching for similar strings.

## Passage 5
- locator: "passage starting 'A trigram is a group of three consecutiv' in the stored markdown"

> A trigram is a group of three consecutive characters taken from a string. We can measure the similarity of two strings by counting the number of trigrams they share. This simple idea turns out to be very effective for measuring the similarity of words in many natural languages.

## Passage 6
- locator: "passage starting 'The index search works by extracting tri' in the stored markdown"

> The index search works by extracting trigrams from the search string and then looking these up in the index. The more trigrams in the search string, the more effective the index search is. Unlike B-tree based searches, the search string need not be left-anchored.

## Passage 7
- locator: "passage starting 'Trigram matching is a very useful tool w' in the stored markdown"

> Trigram matching is a very useful tool when used in conjunction with a full text index. In particular it can help to recognize misspelled input words that will not be matched directly by the full text search mechanism.

## Claim

pg_trgm measures text similarity by trigrams and supports GIN/GiST indexes for fast similarity and LIKE search.

## Stop

Nothing about application-level fuzzy ranking.
