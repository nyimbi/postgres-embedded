# src-pgserver-pypi
- title: pgserver 0.1.4 on PyPI
- publisher: Oscar Moll
- url: https://pypi.org/project/pgserver/
- fetched: 2026-12-18
- sha256: 77cddd2f11f3f3b822318040850867923576f0f4724c2f67ee2efea09095a61c
- conversion: PyPI JSON API description field
- locator: "README, opening paragraph"
- locator: "README, 'To achieve this' bullet 2"
- locator: "line containing 'psql' selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "benchmark-supporting line selected from the stored markdown"
- locator: "line containing 'psql' selected from the stored markdown"

## Passage 1
- locator: "selected from the stored markdown"

> `pgserver` lets you build Postgres-backed python apps with the same convenience afforded by an embedded database (ie, alternatives such as sqlite).

## Passage 2
- locator: "selected from the stored markdown"

> convenience python methods that handle db initialization and server process management, that deals with things that would normally prevent you from running your python app seamlessly on environments like docker containers, a machine you have no root access in, machines with other running postgres servers, google colab, etc.  One main goal of the project is robustness around this.

## Passage 3
- locator: "selected from the stored markdown"

> * For lower-level control, wrappers to all binaries, such as `initdb`, `pg_ctl`, `psql`, `pg_config`. Includes header files in case you wish to build some other extension and use it against these binaries.

## Passage 4
- locator: "selected from the stored markdown"

> * _Convenient cleanup_: server process cleanup is done for you: when the process using pgserver ends, the server is shutdown, including when multiple independent processes call

## Passage 5
- locator: "selected from the stored markdown"

> print(db.psql('create extension vector'))

## Passage 6
- locator: "evidence-supporting line selected from the stored markdown"

> 2. postgres python management: cross-platfurm startup and cleanup including many edge cases, runs on colab etc.

## Passage 7
- locator: "evidence-supporting line selected from the stored markdown"

>     pg = pgserver.get_server(tmp_pg_data, cleanup_mode='stop')

## Claim

pgserver targets pip-only Postgres apps and invests in process management across root-less, container and Colab environments.

## Stop

No extension inventory beyond pgvector, no backup, upgrade or supervision claims, no pricing.
