# src-tool-pytest-leaks
- title: pytest-leaks README
- publisher: the project's maintainers
- url: https://github.com/abalkin/pytest-leaks
- fetched: 2026-12-18
- sha256: 1c40b139944770c7c24649e9ac66b9bff8779dbaf2207cc0cdd76e9100a7f2b5
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'Note that pytest-leaks runs tests severa' in the stored markdown"
- locator: "passage starting 'Note that pytest-leaks runs tests severa' in the stored markdown"

## Passage 1
- locator: "passage starting 'Note that pytest-leaks runs tests severa' in the stored markdown"

> Note that pytest-leaks runs tests several times: if you see test failures that are present only when using pytest-leaks, check that the test does not modify any global state in a way that prevents it from running a second time.

## Passage 2
- locator: "passage starting 'Contributions are very welcome. Tests ca' in the stored markdown"

> Contributions are very welcome. Tests can be run with tox, please ensure the coverage at least stays the same before you submit a pull request.

## Passage 3
- locator: "passage starting '- Detects memory leaks by running py.tes' in the stored markdown"

> - Detects memory leaks by running py.test tests repeatedly and comparing total reference counts between the runs.

## Passage 4
- locator: "passage starting 'Distributed under the terms of the MIT a' in the stored markdown"

> Distributed under the terms of the MIT and PSF licenses, "pytest-leaks" is free and open source software.

## Claim

pytest-leaks detects memory leaks by running tests repeatedly and comparing total reference counts.

## Stop

Nothing about databases specifically.
