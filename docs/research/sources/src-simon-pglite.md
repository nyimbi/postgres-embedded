# src-simon-pglite

- title: PGlite (Simon Willison's Weblog)
- publisher: Simon Willison
- url: https://simonwillison.net/2024/Feb/23/pglite/
- fetched: 2026-12-18
- sha256: a31dce5b44dcbbc10230266476466e98e136b8bb8e1bba0027a24f4bf60b335e
- conversion: pandoc (gfm)

## Passage 1
- locator: "Post body, first paragraph"

> **[PGlite](https://github.com/electric-sql/pglite)** ([via](https://codapi.org/postgres-pglite/ "Anton Zhiyanov's new PostgreSQL playground")) PostgreSQL compiled for WebAssembly and turned into a very neat JavaScript library. Previous attempts at running PostgreSQL in WASM have worked by bundling a full Linux virtual machine - PGlite just bundles a compiled PostgreSQL itself, which brings the size down to an impressive 3.7MB gzipped.

## Passage 2
- locator: "Post body, second paragraph"

> I built [this interactive demo](https://simonw.github.io/observable-framework-experiments/postgresql) of PGlite using Observable Framework, [source code here](https://github.com/simonw/observable-framework-experiments/blob/main/docs/postgresql.md?plain=1).

## Claim

An independent practitioner reports PGlite as compiled PostgreSQL in WASM at ~3.7MB gzipped, without a Linux VM.

## Stop

A short blog post: no benchmark numbers beyond size, no lifecycle or extension detail.
