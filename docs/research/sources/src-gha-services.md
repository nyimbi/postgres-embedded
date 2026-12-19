# src-gha-services
- title: GitHub Actions workflow syntax (services)
- publisher: GitHub
- url: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- fetched: 2026-12-18
- sha256: e3b11ae09d82298a61d07bcb9e8d6064c5a5942a9610e2607986e43d44a24c02
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'This example creates two services: nginx' in the stored markdown"
- locator: "passage starting 'This example creates two services: nginx' in the stored markdown"

## Passage 1
- locator: "passage starting 'This example creates two services: nginx' in the stored markdown"

> This example creates two services: nginx and redis. When you specify the container port but not the host port, the container port is randomly assigned to a free port on the host. GitHub sets the assigned host port in the `${{job.services.<service_name>.ports}}`

## Passage 2
- locator: "passage starting 'Used to host service containers for a jo' in the stored markdown"

> Used to host service containers for a job in a workflow. Service containers are useful for creating databases or cache services like Redis. The runner automatically creates a Docker network and manages the life cycle of the service containers.

## Passage 3
- locator: "passage starting 'GitHub Actions does not guarantee the or' in the stored markdown"

> GitHub Actions does not guarantee the order that matrix jobs will run in. Ensure that the output name is unique, otherwise the last matrix job that runs and sets the output will override the output value. An output with an empty value is not set, so it does not override a value set by another matrix job.

## Passage 4
- locator: "passage starting 'GitHub only displays the first 1,000 che' in the stored markdown"

> GitHub only displays the first 1,000 checks, however, you can run an unlimited number of steps as long as you are within the workflow usage limits. For more information, see Billing and usage for GitHub-hosted runners and Actions limits for self-hosted runner usage limits.

## Claim

GitHub Actions service containers provide backing services (such as databases) to jobs, with health checks.

## Stop

A very large reference page: only the services section is relevant.
