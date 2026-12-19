# src-django-testing
- title: Django documentation: Testing
- publisher: Django Software Foundation
- url: https://docs.djangoproject.com/en/stable/topics/testing/overview/
- fetched: 2026-12-18
- sha256: c2bcfb3f681daf1144afcd5f487023eefdb47440c62e7e5f8b53422bd032db00
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'Once the test database has been created,' in the stored markdown"
- locator: "passage starting 'Once the test database has been created,' in the stored markdown"
- locator: "passage starting 'Once the test database has been created,' in the stored markdown"
- locator: "passage starting 'Once the test database has been created,' in the stored markdown"
- locator: "passage starting 'Once the test database has been created,' in the stored markdown"

## Passage 1
- locator: "passage starting 'Once the test database has been created,' in the stored markdown"

> Once the test database has been created, Django will run your tests. If everything goes well, you’ll see something like this:

## Passage 2
- locator: "passage starting 'Note that the return code for the test-r' in the stored markdown"

> Note that the return code for the test-runner script is 1 for any number of failed tests (whether the failure was caused by an error, a failed assertion, or an unexpected success). If all the tests pass, the return code is 0. This feature is useful if you’re using the test-runner script in a shell script and need to test for success or failure at that level.

## Passage 3
- locator: "passage starting 'Tests that require a database (namely, m' in the stored markdown"

> Tests that require a database (namely, model tests) will not use your “real” (production) database. Separate, blank databases are created for the tests.

## Passage 4
- locator: "passage starting 'Regardless of whether the tests pass or ' in the stored markdown"

> Regardless of whether the tests pass or fail, the test databases are destroyed when all the tests have been executed.

## Passage 5
- locator: "passage starting 'transaction to provide isolation:' in the stored markdown"

> transaction to provide isolation:

## Passage 6
- locator: "passage starting 'Any initial data loaded in migrations wi' in the stored markdown"

> Any initial data loaded in migrations will only be available in `TestCase`

## Passage 7
- locator: "passage starting 'transactional database and be using `Tes' in the stored markdown"

> transactional database and be using `TestCase`

## Claim

Django creates and tears down a test database per test run and supports transaction rollback per test.

## Stop

Nothing about non-Django frameworks.
