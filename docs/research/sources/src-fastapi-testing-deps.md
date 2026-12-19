# src-fastapi-testing-deps

- title: FastAPI documentation: Testing Dependencies with Overrides
- publisher: FastAPI project
- url: https://fastapi.tiangolo.com/advanced/testing-dependencies/
- fetched: 2026-12-18
- sha256: 5c1c9364622b30ee89db3f04d19b49d215227ddb6f76b5d68b06a7a63536dbf7
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'For these cases, your **FastAPI** applic' in the stored markdown"

> For these cases, your **FastAPI** application has an attribute `app.dependency_overrides`

## Passage 2
- locator: "passage starting 'Then you can reset your overrides (remov' in the stored markdown"

> Then you can reset your overrides (remove them) by setting `app.dependency_overrides`

## Passage 3
- locator: "passage starting 'app.dependency_overrides[common_paramete' in the stored markdown"

> app.dependency_overrides[common_parameters] = override_dependency

## Passage 4
- locator: "passage starting 'app.dependency_overrides[common_paramete' in the stored markdown"

> app.dependency_overrides[common_parameters] = override_dependency

## Claim

FastAPI provides app.dependency_overrides to replace dependencies in tests.

## Stop

Nothing about databases.
