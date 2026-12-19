# src-tool-toxiproxy

- title: Toxiproxy README
- publisher: the project's maintainers
- url: https://github.com/Shopify/toxiproxy
- fetched: 2026-12-18
- sha256: bb77d65afa1a98491a11c7eab1fb81cb397b1b9f7de2c63e4297b0aa013b1d0c
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting '**GET /proxies**- List existing proxies ' in the stored markdown"

> **GET /proxies**- List existing proxies and their toxics**POST /proxies**- Create a new proxy**POST /populate**- Create or replace a list of proxies**GET /proxies/{proxy}**- Show the proxy with all its active toxics**POST /proxies/{proxy}**- Update a proxy's fields**DELETE /proxies/{proxy}**- Delete an existing proxy**GET /proxies/{proxy}/toxics**- List active toxics**POST /proxies/{proxy}/toxics**- Create a new toxic**GET /proxies/{proxy}/toxics/{toxic}**- Get an active toxic's fields**POST /proxies/{proxy}/toxics/{toxic}**- Update an active toxic**DELETE /proxies/{proxy}/toxics/{toxic}**- Remove an active toxic**POST /reset**- Enable all proxies and remove all active toxics**GET /version**- Returns the server version number**GET /metrics**- Returns Prometheus-compatible metrics

## Passage 2
- locator: "passage starting 'Toxics manipulate the pipe between the c' in the stored markdown"

> Toxics manipulate the pipe between the client and upstream. They can be added and removed from proxies using the HTTP api. Each toxic has its own parameters to change how it affects the proxy links.

## Passage 3
- locator: "passage starting 'For example, to add 1000ms of latency to' in the stored markdown"

> For example, to add 1000ms of latency to the response of MySQL from the Ruby client:

## Claim

Toxiproxy simulates network conditions and failures (latency, errors, timeouts) between an app and its dependencies.

## Stop

Nothing about database-specific failures.
