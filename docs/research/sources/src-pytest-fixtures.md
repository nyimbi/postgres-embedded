# src-pytest-fixtures

- title: pytest documentation: How to use fixtures
- publisher: pytest project
- url: https://docs.pytest.org/en/stable/how-to/fixtures.html
- fetched: 2026-12-18
- sha256: 3d7c00411f5630f5974c2d009bdd18acb09161ea0b51d436603aa1117cca751a
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'fixture' selected from the stored markdown (passage 1)"

> The chance that a state-changing operation can fail but still modify state is negligible, as most of these operations tend to be transaction-based (at least at the level of testing where state could be left behind). So if we make sure that any successful state-changing action gets torn down by moving it to a separate fixture function and separating it from other, potentially failing state-changing actions, then our tests will stand the best chance at leaving the test environment the way they found it.

## Passage 2
- locator: "keyword 'fixture' selected from the stored markdown (passage 2)"

> Fixture functions can be parametrized in which case they will be called multiple times, each time executing the set of dependent tests, i.e. the tests that depend on this fixture. Test functions usually do not need to be aware of their re-running. Fixture parametrization helps to write exhaustive functional tests for components which themselves can be configured in multiple ways.

## Claim

pytest fixtures are dependency-injected setup/teardown functions whose scopes and finalizers define when resources start and stop.

## Stop

Nothing about databases or parallelism.
