# src-pytest-fixtures
- title: pytest documentation: How to use fixtures
- publisher: pytest project
- url: https://docs.pytest.org/en/stable/how-to/fixtures.html
- fetched: 2026-12-18
- sha256: 3d7c00411f5630f5974c2d009bdd18acb09161ea0b51d436603aa1117cca751a
- conversion: trafilatura 2.0 (markdown)
- locator: "keyword 'fixture' selected from the stored markdown (passage 1)"
- locator: "keyword 'fixture' selected from the stored markdown (passage 2)"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "method-supporting line selected from the stored markdown"
- locator: "method-supporting line selected from the stored markdown"
- locator: "method-supporting line selected from the stored markdown"

## Passage 1
- locator: "selected from the stored markdown"

> The chance that a state-changing operation can fail but still modify state is negligible, as most of these operations tend to be transaction-based (at least at the level of testing where state could be left behind). So if we make sure that any successful state-changing action gets torn down by moving it to a separate fixture function and separating it from other, potentially failing state-changing actions, then our tests will stand the best chance at leaving the test environment the way they found it.

## Passage 2
- locator: "selected from the stored markdown"

> Fixture functions can be parametrized in which case they will be called multiple times, each time executing the set of dependent tests, i.e. the tests that depend on this fixture. Test functions usually do not need to be aware of their re-running. Fixture parametrization helps to write exhaustive functional tests for components which themselves can be configured in multiple ways.

## Passage 3
- locator: "selected from the stored markdown"

> pytest minimizes the number of active fixtures during test runs. If you have a parametrized fixture, then all the tests using it will first execute with one instance and then finalizers are called before the next fixture instance is created. Among other things, this eases testing of applications which create and use global state.

## Passage 4
- locator: "selected from the stored markdown"

> Once pytest figures out a linear order for the fixtures, it will run each one up until it returns or yields, and then move on to the next fixture in the list to do the same thing.

## Passage 5
- locator: "selected from the stored markdown"

> One of pytest’s greatest strengths is its extremely flexible fixture system. It allows us to boil down complex requirements for tests into more simple and organized functions, where we only need to have each one describe the things they are dependent on. We’ll get more into this further down, but for now, here’s a quick example to demonstrate how fixtures can use other fixtures:

## Passage 6
- locator: "method-supporting line selected from the stored markdown"

> When we run our tests, we’ll want to make sure they clean up after themselves so they don’t mess with any other tests (and also so that we don’t leave behind a mountain of test data to bloat the system). Fixtures in pytest offer a very useful teardown system, which allows us to define the specific steps necessary for each fixture to clean up after itself.

## Passage 7
- locator: "method-supporting line selected from the stored markdown"

> When pytest goes to run a test, it looks at the parameters in that test function’s signature, and then searches for fixtures that have the same names as those parameters. Once pytest finds them, it runs those fixtures, captures what they returned (if anything), and passes those objects into the test function as arguments.

## Claim

pytest fixtures are dependency-injected setup/teardown functions whose scopes and finalizers define when resources start and stop.

## Stop

Nothing about databases or parallelism.
