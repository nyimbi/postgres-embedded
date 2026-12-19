# src-cibuildwheel

- title: cibuildwheel documentation
- publisher: cibuildwheel project
- url: https://cibuildwheel.pypa.io/en/stable/
- fetched: 2026-12-18
- sha256: 43eec86675d0218fb7ae678e6139b5704337bea628144279b05bfcd75829b9e9
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'Building and testing wheels executes arb' in the stored markdown"

> Building and testing wheels executes arbitrary code from your project and its dependencies. Although cibuildwheel uses OCI containers and Pyodide for some builds, these provide no security guarantees - the code you're building and testing has full access to the environment that's invoking cibuildwheel.

## Passage 2
- locator: "passage starting 'runs on your CI server - currently it su' in the stored markdown"

> runs on your CI server - currently it supports GitHub Actions, Azure Pipelines, CircleCI, and GitLab CI - and it builds and tests your wheels across all of your platforms.

## Claim

cibuildwheel builds and tests wheels across platforms and Python versions in CI.

## Stop

Nothing about runtime database behaviour.
