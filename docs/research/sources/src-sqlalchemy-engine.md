# src-sqlalchemy-engine

- title: SQLAlchemy documentation: Engine Configuration
- publisher: SQLAlchemy project
- url: https://docs.sqlalchemy.org/en/20/core/engines.html
- fetched: 2026-12-18
- sha256: be7e63d276d08e0e38983dae746b57543bed99725fa5d81359d2d21da0c25afa
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'create_engine' selected from the stored markdown (passage 1)"

> object. For dynamic password generation per connect, see Generating dynamic authentication tokens.**host**¶ – The name of the host.**port**¶ – The port number.**database**¶ – The database name.**query**¶ – A dictionary of string keys to string values to be passed to the dialect and/or the DBAPI upon connect. To specify non-string parameters to a Python DBAPI directly, use the`create_engine.connect_args`

## Passage 2
- locator: "keyword 'create_engine' selected from the stored markdown (passage 2)"

> **configuration**¶ – A dictionary (typically produced from a config file, but this is not a requirement). Items whose keys start with the value of ‘prefix’ will have that prefix stripped, and will then be passed to`create_engine()`

## Passage 3
- locator: "line containing 'create_engine' selected from the stored markdown"

> , etc. The ‘prefix’ argument indicates the prefix to be searched for. Each matching key (after the prefix is stripped) is treated as though it were the corresponding keyword argument to a`create_engine()`

## Claim

SQLAlchemy engines are created from a URL with pooling options, and are the connection factory for the ORM.

## Stop

Nothing about testing fixtures.
