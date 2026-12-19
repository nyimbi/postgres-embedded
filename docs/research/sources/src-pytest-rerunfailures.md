# src-pytest-rerunfailures
- title: pytest-rerunfailures README
- publisher: pytest-rerunfailures project
- url: https://github.com/pytest-dev/pytest-rerunfailures
- fetched: 2026-12-18
- sha256: e477bc0dee74bec392e740abe6dab6c1674e107506cb96d3d80b56cd06ff884e
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'test_report.py RRF =====================' in the stored markdown"
- locator: "passage starting 'test_report.py RRF =====================' in the stored markdown"

## Passage 1
- locator: "passage starting 'test_report.py RRF =====================' in the stored markdown"

> test_report.py RRF ================================== FAILURES ================================== __________________________________ test_fail _________________________________ def test_fail(): > assert False E assert False test_report.py:9: AssertionError ============================ rerun test summary info ========================= RERUN test_report.py::test_fail RERUN test_report.py::test_fail FAILED test_report.py::test_fail ============================ short test summary info ========================= FAIL test_report.py::test_fail ======================= 1 failed, 2 rerun in 0.02 seconds ====================

## Passage 2
- locator: "passage starting ', and whichever runs first prevents the ' in the stored markdown"

> , and whichever runs first prevents the other from working, so tests are not re-run. - When the core --pdb flag is used, reruns are disabled (a warning is

## Passage 3
- locator: "passage starting 'pytest-rerunfailures is a plugin for pyt' in the stored markdown"

> pytest-rerunfailures is a plugin for pytest that re-runs tests to eliminate intermittent failures.

## Claim

pytest-rerunfailures reruns failing tests a number of times, the raw material for a quarantine policy.

## Stop

Nothing about classifying flaky versus real failures.
