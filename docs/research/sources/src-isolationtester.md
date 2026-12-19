# src-isolationtester

- title: PostgreSQL isolation tester README
- publisher: PostgreSQL Global Development Group
- url: https://raw.githubusercontent.com/postgres/postgres/master/src/test/isolation/README
- fetched: 2026-12-19
- sha256: f13f7a1b0c933a27a7055a6b17a7da917ead5b047e0ca60106e72f006a5a1547
- conversion: none (markdown fetched as-is)

## Passage 1
- locator: line selection from the stored markdown

> set to at least 3; therefore they are not run by default.  To include them in

## Passage 2
- locator: line selection from the stored markdown

> Each step may contain commands that block until further action has been taken

## Passage 3
- locator: line selection from the stored markdown

> permutations, i.e. those that would not expect a blocked session to execute a

## Passage 4
- locator: line selection from the stored markdown

> command.  If a test fails to follow that rule, isolationtester will cancel it

## Claim

The isolation tester runs concurrent SQL sessions against specific interleavings to test isolation behaviour.

## Stop

A developer README, not the full specification.
