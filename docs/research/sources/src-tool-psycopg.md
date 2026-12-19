# src-tool-psycopg

- title: psycopg README
- publisher: the project's maintainers
- url: https://github.com/psycopg/psycopg
- fetched: 2026-12-18
- sha256: 493440e36be9849ffdbb1f73a3c97d2c7289eb79d7ab4ee972d3f4357c858528
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'python -m venv .venv source .venv/bin/ac' in the stored markdown"

> python -m venv .venv source .venv/bin/activate # Install the base Psycopg package in editable mode pip install --config-settings editable_mode=strict -e "./psycopg[dev,test]" # Install the connection pool package in editable mode pip install --config-settings editable_mode=strict -e ./psycopg_pool # Install the C speedup extension pip install ./psycopg_c

## Passage 2
- locator: "passage starting 'directory contains an optimization modul' in the stored markdown"

> directory contains an optimization module written in C/Cython. In order to build it you will need a few development tools: please look at Local installation in the docs for the details. - The

## Claim

psycopg is the PostgreSQL driver for Python, with typed cursors, connection pooling and server-side cursors.

## Stop

Nothing about embedded servers.
