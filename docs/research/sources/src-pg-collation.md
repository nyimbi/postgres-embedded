# src-pg-collation

- title: PostgreSQL documentation: Collation
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/collation.html
- fetched: 2026-12-18
- sha256: fb7584385b98251f30ab701441004749c8e9e3063feab05ffaed8dcbde81dd72
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'collation' selected from the stored markdown (passage 1)"

> A collation is either *deterministic* or *nondeterministic*. A deterministic collation uses deterministic comparisons, which means that it considers strings to be equal only if they consist of the same byte sequence. Nondeterministic comparison may determine strings to be equal even if they consist of different bytes. Typical situations include case-insensitive comparison, accent-insensitive comparison, as well as comparison of strings in different Unicode normal forms. It is up to the collation provider to actually implement such insensitive comparisons; the deterministic flag only determines whether ties are to be broken using bytewise comparison. See also Unicode Technical Standard 10 for more information on the terminology.

## Passage 2
- locator: "keyword 'collation' selected from the stored markdown (passage 2)"

> -- ignore differences in accents and case CREATE COLLATION ignore_accent_case (provider = icu, deterministic = false, locale = 'und-u-ks-level1'); SELECT 'Å' = 'A' COLLATE ignore_accent_case; -- true SELECT 'z' = 'Z' COLLATE ignore_accent_case; -- true -- upper case letters sort before lower case. CREATE COLLATION upper_first (provider = icu, locale = 'und-u-kf-upper'); SELECT 'B' < 'b' COLLATE upper_first; -- true -- treat digits numerically and ignore punctuation CREATE COLLATION num_ignore_punct (provider = icu, deterministic = false, locale = 'und-u-ka-shifted-kn'); SELECT 'id-45' < 'id-123' COLLATE num_ignore_punct; -- true SELECT 'w;x*y-z' = 'wxyz' COLLATE num_ignore_punct; -- true

## Claim

PostgreSQL collations may be deterministic or nondeterministic, affecting equality and sort order of text.

## Stop

Nothing about libc upgrade effects on indexes (a related but separate operational concern).
