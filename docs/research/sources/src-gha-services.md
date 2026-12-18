# src-gha-services

- title: GitHub Actions workflow syntax (services)
- publisher: GitHub
- url: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- fetched: 2026-12-18
- sha256: e3b11ae09d82298a61d07bcb9e8d6064c5a5942a9610e2607986e43d44a24c02
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'services' selected from the stored markdown (passage 1)"

> This example creates two services: nginx and redis. When you specify the container port but not the host port, the container port is randomly assigned to a free port on the host. GitHub sets the assigned host port in the `${{job.services.<service_name>.ports}}`

## Passage 2
- locator: "keyword 'services' selected from the stored markdown (passage 2)"

> Used to host service containers for a job in a workflow. Service containers are useful for creating databases or cache services like Redis. The runner automatically creates a Docker network and manages the life cycle of the service containers.

## Claim

GitHub Actions service containers provide backing services (such as databases) to jobs, with health checks.

## Stop

A very large reference page: only the services section is relevant.
