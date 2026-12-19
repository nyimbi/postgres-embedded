# src-pytest-fixtures
- title: pytest documentation: How to use fixtures
- publisher: pytest project
- url: https://docs.pytest.org/en/stable/how-to/fixtures.html
- fetched: 2026-12-18
- sha256: 3d7c00411f5630f5974c2d009bdd18acb09161ea0b51d436603aa1117cca751a
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'The chance that a state-changing operati' in the stored markdown"
- locator: "passage starting 'The chance that a state-changing operati' in the stored markdown"
- locator: "passage starting 'The chance that a state-changing operati' in the stored markdown"
- locator: "passage starting 'The chance that a state-changing operati' in the stored markdown"
- locator: "passage starting 'The chance that a state-changing operati' in the stored markdown"
- locator: "passage starting 'The chance that a state-changing operati' in the stored markdown"
- locator: "passage starting 'The chance that a state-changing operati' in the stored markdown"
- locator: "passage starting 'The chance that a state-changing operati' in the stored markdown"
- locator: "passage starting 'The chance that a state-changing operati' in the stored markdown"
- locator: "passage starting 'The chance that a state-changing operati' in the stored markdown"
- locator: "passage starting 'The chance that a state-changing operati' in the stored markdown"
- locator: "passage starting 'The chance that a state-changing operati' in the stored markdown"
- locator: "passage starting 'The chance that a state-changing operati' in the stored markdown"
- locator: "passage starting 'The chance that a state-changing operati' in the stored markdown"

## Passage 1
- locator: "passage starting 'The chance that a state-changing operati' in the stored markdown"

> The chance that a state-changing operation can fail but still modify state is negligible, as most of these operations tend to be transaction-based (at least at the level of testing where state could be left behind). So if we make sure that any successful state-changing action gets torn down by moving it to a separate fixture function and separating it from other, potentially failing state-changing actions, then our tests will stand the best chance at leaving the test environment the way they found it.

## Passage 2
- locator: "passage starting 'Fixture functions can be parametrized in' in the stored markdown"

> Fixture functions can be parametrized in which case they will be called multiple times, each time executing the set of dependent tests, i.e. the tests that depend on this fixture. Test functions usually do not need to be aware of their re-running. Fixture parametrization helps to write exhaustive functional tests for components which themselves can be configured in multiple ways.

## Passage 3
- locator: "passage starting 'pytest minimizes the number of active fi' in the stored markdown"

> pytest minimizes the number of active fixtures during test runs. If you have a parametrized fixture, then all the tests using it will first execute with one instance and then finalizers are called before the next fixture instance is created. Among other things, this eases testing of applications which create and use global state.

## Passage 4
- locator: "passage starting 'Once pytest figures out a linear order f' in the stored markdown"

> Once pytest figures out a linear order for the fixtures, it will run each one up until it returns or yields, and then move on to the next fixture in the list to do the same thing.

## Passage 5
- locator: "passage starting 'One of pytest’s greatest strengths is it' in the stored markdown"

> One of pytest’s greatest strengths is its extremely flexible fixture system. It allows us to boil down complex requirements for tests into more simple and organized functions, where we only need to have each one describe the things they are dependent on. We’ll get more into this further down, but for now, here’s a quick example to demonstrate how fixtures can use other fixtures:

## Passage 6
- locator: "passage starting 'When we run our tests, we’ll want to mak' in the stored markdown"

> When we run our tests, we’ll want to make sure they clean up after themselves so they don’t mess with any other tests (and also so that we don’t leave behind a mountain of test data to bloat the system). Fixtures in pytest offer a very useful teardown system, which allows us to define the specific steps necessary for each fixture to clean up after itself.

## Passage 7
- locator: "passage starting 'When pytest goes to run a test, it looks' in the stored markdown"

> When pytest goes to run a test, it looks at the parameters in that test function’s signature, and then searches for fixtures that have the same names as those parameters. Once pytest finds them, it runs those fixtures, captures what they returned (if anything), and passes those objects into the test function as arguments.

## Passage 8
- locator: "passage starting 'Usually projects that provide pytest sup' in the stored markdown"

> Usually projects that provide pytest support will use entry points, so just installing those projects into an environment will make those fixtures available for use.

## Passage 9
- locator: "passage starting 'Once the test is finished, pytest will g' in the stored markdown"

> Once the test is finished, pytest will go back down the list of fixtures, but in

## Passage 10
- locator: "passage starting 'We have to be careful though, because py' in the stored markdown"

> We have to be careful though, because pytest will run that finalizer once it’s been added, even if that fixture raises an exception after adding the finalizer. So to make sure we don’t run the finalizer code when we wouldn’t need to, we would only add the finalizer once the fixture would have done something that we’d need to teardown.

## Passage 11
- locator: "passage starting 'One of the things that makes pytest’s fi' in the stored markdown"

> One of the things that makes pytest’s fixture system so powerful, is that it gives us the ability to define a generic setup step that can be reused over and over, just like a normal function would be used. Two different tests can request the same fixture and have pytest give each test their own result from that fixture.

## Claim

pytest fixtures are dependency-injected setup/teardown functions whose scopes and finalizers define when resources start and stop.

## Stop

Nothing about databases or parallelism.
