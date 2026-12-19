# src-pg-collation
- title: PostgreSQL documentation: Collation
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/collation.html
- fetched: 2026-12-18
- sha256: fb7584385b98251f30ab701441004749c8e9e3063feab05ffaed8dcbde81dd72
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'A collation is either *deterministic* or' in the stored markdown"
- locator: "passage starting 'A collation is either *deterministic* or' in the stored markdown"

## Passage 1
- locator: "passage starting 'A collation is either *deterministic* or' in the stored markdown"

> A collation is either *deterministic* or *nondeterministic*. A deterministic collation uses deterministic comparisons, which means that it considers strings to be equal only if they consist of the same byte sequence. Nondeterministic comparison may determine strings to be equal even if they consist of different bytes. Typical situations include case-insensitive comparison, accent-insensitive comparison, as well as comparison of strings in different Unicode normal forms. It is up to the collation provider to actually implement such insensitive comparisons; the deterministic flag only determines whether ties are to be broken using bytewise comparison. See also Unicode Technical Standard 10 for more information on the terminology.

## Passage 2
- locator: "passage starting '-- ignore differences in accents and cas' in the stored markdown"

> -- ignore differences in accents and case CREATE COLLATION ignore_accent_case (provider = icu, deterministic = false, locale = 'und-u-ks-level1'); SELECT 'Å' = 'A' COLLATE ignore_accent_case; -- true SELECT 'z' = 'Z' COLLATE ignore_accent_case; -- true -- upper case letters sort before lower case. CREATE COLLATION upper_first (provider = icu, locale = 'und-u-kf-upper'); SELECT 'B' < 'b' COLLATE upper_first; -- true -- treat digits numerically and ignore punctuation CREATE COLLATION num_ignore_punct (provider = icu, deterministic = false, locale = 'und-u-ka-shifted-kn'); SELECT 'id-45' < 'id-123' COLLATE num_ignore_punct; -- true SELECT 'w;x*y-z' = 'wxyz' COLLATE num_ignore_punct; -- true

## Passage 3
- locator: "passage starting 'CREATE COLLATION case_insensitive (provi' in the stored markdown"

> CREATE COLLATION case_insensitive (provider = icu, locale = 'und-u-ks-level2', deterministic = false); CREATE COLLATION ignore_accents (provider = icu, locale = 'und-u-ks-level1-kc-true', deterministic = false);

## Passage 4
- locator: "passage starting 'CREATE COLLATION level3 (provider = icu,' in the stored markdown"

> CREATE COLLATION level3 (provider = icu, deterministic = false, locale = 'und-u-ka-shifted-ks-level3'); CREATE COLLATION level4 (provider = icu, deterministic = false, locale = 'und-u-ka-shifted-ks-level4'); CREATE COLLATION identic (provider = icu, deterministic = false, locale = 'und-u-ka-shifted-ks-identic'); -- invisible separator ignored at all levels except identic SELECT 'ab' = U&'a\2063b' COLLATE level4; -- true SELECT 'ab' = U&'a\2063b' COLLATE identic; -- false -- punctuation ignored at level3 but not at level 4 SELECT 'x-y' = 'x_y' COLLATE level3; -- true SELECT 'x-y' = 'x_y' COLLATE level4; -- false

## Passage 5
- locator: "passage starting 'Additional collations may be available d' in the stored markdown"

> Additional collations may be available depending on operating system support. The efficiency and stability of these additional collations depend on the collation provider, the provider version, and the locale.

## Passage 6
- locator: "passage starting 'CREATE COLLATION ebcdic (provider = icu,' in the stored markdown"

> CREATE COLLATION ebcdic (provider = icu, locale = 'und', rules = $$ & ' ' < '.' < '<' < '(' < '+' < \| < '&' < '!' < '$' < '*' < ')' < ';' < '-' < '/' < ',' < '%' < '_' < '>' < '?' < '`' < ':' < '#' < '@' < \' < '=' < '"' <*a-r < '~' <*s-z < '^' < '[' < ']' < '{' <*A-I < '}' <*J-R < '\' <*S-Z <*0-9 $$); SELECT c FROM (VALUES ('a'), ('b'), ('A'), ('B'), ('1'), ('2'), ('!'), ('^')) AS x(c) ORDER BY c COLLATE ebcdic; c --- ! a b ^ A B 1 2

## Claim

PostgreSQL collations may be deterministic or nondeterministic, affecting equality and sort order of text.

## Stop

Nothing about libc upgrade effects on indexes (a related but separate operational concern).
