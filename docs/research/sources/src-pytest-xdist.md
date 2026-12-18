# src-pytest-xdist
- title: pytest-xdist documentation
- publisher: pytest-xdist project
- url: https://pytest-xdist.readthedocs.io/en/stable/
- fetched: 2026-12-18
- sha256: dda1e7671170b208d1466576bde30b3279afebecac5d6bc22fd4d3aec13ebade
- conversion: trafilatura 2.0 (markdown)
- locator: "keyword 'worker' selected from the stored markdown (passage 1)"
- locator: "keyword 'worker' selected from the stored markdown (passage 2)"

## Passage 1
- locator: "selected from the stored markdown"

> With this call, pytest will spawn a number of workers processes equal to the number of available CPUs, and distribute the tests randomly across them.

## Passage 2
- locator: "selected from the stored markdown"

> : run your tests repeatedly in a subprocess. After each run pytest waits until a file in your project changes and then re-runs the previously failing tests. This is repeated until all tests pass after which again a full run is performed (DEPRECATED).Sending tests to remote SSH accounts coverage: you can specify different Python interpreters or different platforms and run tests in parallel on all of them.

## Passage 3
- locator: "method-supporting line selected from the stored markdown"

> from the controller node in workers - Specifying test exec environments in an ini file

## Claim

pytest-xdist distributes tests across worker processes, so shared resources must be per-worker.

## Stop

Nothing about database provisioning.
