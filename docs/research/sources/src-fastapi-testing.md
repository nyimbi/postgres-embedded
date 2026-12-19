# src-fastapi-testing

- title: FastAPI documentation: Testing
- publisher: FastAPI project
- url: https://fastapi.tiangolo.com/tutorial/testing/
- fetched: 2026-12-18
- sha256: 479c3a8e57c24407ed853da455f7fa6dea85b97b48b2e9c810462f901456e764
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'functions in your tests apart from sendi' in the stored markdown"

> functions in your tests apart from sending requests to your FastAPI application (e.g. asynchronous database functions), have a look at the Async Tests in the advanced tutorial.

## Passage 2
- locator: "passage starting 'If you have a Pydantic model in your tes' in the stored markdown"

> If you have a Pydantic model in your test and you want to send its data to the application during testing, you can use the `jsonable_encoder`

## Claim

FastAPI tests use TestClient against the app, with dependency overrides for test doubles.

## Stop

Nothing about database fixtures.
