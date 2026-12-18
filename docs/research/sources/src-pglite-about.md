# src-pglite-about

- title: What is PGlite
- publisher: Electric SQL
- url: https://pglite.dev/docs/about
- fetched: 2026-12-18
- sha256: 2d30f6ca14cad7bcc139ae4335ade3c66b6d44c0e293dee966d594d94a33fb8f
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "§ What is PGlite, first paragraph"

> PGlite is a WASM Postgres build packaged into a TypeScript/JavaScript client library, that enables you to run Postgres in the browser, Node.js and Bun, with no need to install any other dependencies. It's under 3mb Gzipped, and has support for many Postgres extensions, including pgvector.

## Passage 2
- locator: "§ What is PGlite, fifth paragraph"

> Unlike previous "Postgres in the browser" projects, PGlite does not use a Linux virtual machine - it is simply Postgres in WASM.

## Claim

PGlite embeds Postgres as WASM inside a JS runtime, usable in-memory or persisted, with extension support that includes pgvector.

## Stop

The page says nothing about server lifecycle management, backups, upgrades, multi-connection use, or a Python interface.
