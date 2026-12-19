# src-mutmut

- title: mutmut README
- publisher: mutmut project
- url: https://github.com/boxed/mutmut
- fetched: 2026-12-18
- sha256: f4c891c351e68a159fb259c3fd695b798b260d286613a8254095e89350c99b01
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'In big code bases some functions are cal' in the stored markdown"

> In big code bases some functions are called incidentally by huge swaths of the codebase, but you really don't want tests that hit those executions to count for mutation testing purposes. Incidentally tested functions lead to slow mutation testing as hundreds of tests can be checked for things that should have clean and fast unit tests, and it leads to bad test suites as any introduced bug in those base functions will lead to many tests that fail which are hard to understand how they relate to the function with the change.

## Passage 2
- locator: "passage starting 'You can disable mutation types that are ' in the stored markdown"

> You can disable mutation types that are not useful for your codebase. For example, SQL keywords and HTTP header names are often case-insensitive, so their lowercase and uppercase string mutants may be equivalent:

## Claim

mutmut mutates source and reports which mutations the tests failed to kill, measuring test strength.

## Stop

Nothing about SQL specifically.
