# src-tool-pytest-split

- title: pytest-split README
- publisher: the project's maintainers
- url: https://github.com/jerry-git/pytest-split
- fetched: 2026-12-19
- sha256: 0d0585c84fd6ae93bf84652f5fd1b1c49077e0913d4d054b5c522bd5877fc611
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'However, when there are major changes in' in the stored markdown"

> However, when there are major changes in the suite compared to what's stored in .test_durations, it's recommended to update the duration information with `--store-durations`

## Passage 2
- locator: "passage starting 'This produces .test_durations file which' in the stored markdown"

> This produces .test_durations file which should be stored in the repo in order to have it available during future test runs.

## Passage 3
- locator: "passage starting "is great but it's not suitable for all u" in the stored markdown"

> is great but it's not suitable for all use cases. For example, some test suites may be fragile considering the order in which the tests are executed. This is of course a fundamental problem in the suite itself but sometimes it's not worth the effort to refactor, especially if the suite is huge (and smells a bit like legacy). Additionally,`pytest-split`

## Claim

pytest-split distributes tests across jobs using recorded durations and a group count.

## Stop

Nothing about databases.
