# src-sqlalchemy-engine
- title: SQLAlchemy documentation: Engine Configuration
- publisher: SQLAlchemy project
- url: https://docs.sqlalchemy.org/en/20/core/engines.html
- fetched: 2026-12-18
- sha256: be7e63d276d08e0e38983dae746b57543bed99725fa5d81359d2d21da0c25afa
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'object. For dynamic password generation ' in the stored markdown"
- locator: "passage starting 'object. For dynamic password generation ' in the stored markdown"
- locator: "passage starting 'object. For dynamic password generation ' in the stored markdown"
- locator: "passage starting 'object. For dynamic password generation ' in the stored markdown"
- locator: "passage starting 'object. For dynamic password generation ' in the stored markdown"
- locator: "passage starting 'object. For dynamic password generation ' in the stored markdown"
- locator: "passage starting 'object. For dynamic password generation ' in the stored markdown"
- locator: "passage starting 'object. For dynamic password generation ' in the stored markdown"
- locator: "passage starting 'object. For dynamic password generation ' in the stored markdown"
- locator: "passage starting 'object. For dynamic password generation ' in the stored markdown"

## Passage 1
- locator: "passage starting 'object. For dynamic password generation ' in the stored markdown"

> object. For dynamic password generation per connect, see Generating dynamic authentication tokens.**host**¶ – The name of the host.**port**¶ – The port number.**database**¶ – The database name.**query**¶ – A dictionary of string keys to string values to be passed to the dialect and/or the DBAPI upon connect. To specify non-string parameters to a Python DBAPI directly, use the`create_engine.connect_args`

## Passage 2
- locator: "passage starting '**configuration**¶ – A dictionary (typic' in the stored markdown"

> **configuration**¶ – A dictionary (typically produced from a config file, but this is not a requirement). Items whose keys start with the value of ‘prefix’ will have that prefix stripped, and will then be passed to`create_engine()`

## Passage 3
- locator: "passage starting ', etc. The ‘prefix’ argument indicates t' in the stored markdown"

> , etc. The ‘prefix’ argument indicates the prefix to be searched for. Each matching key (after the prefix is stripped) is treated as though it were the corresponding keyword argument to a`create_engine()`

## Passage 4
- locator: "passage starting 'and related methods.The function accepts' in the stored markdown"

> and related methods.The function accepts a URL which is used only to determine the kind of dialect to be used, as well as an “executor” callable function which will receive a SQL expression object and parameters, which can then be echoed or otherwise printed. The executor’s return value is not handled, nor does the engine allow regular string statements to be invoked, and is therefore only useful for DDL that is sent to the database without receiving any results.

## Passage 5
- locator: "passage starting '**drivername**¶ – the name of the databa' in the stored markdown"

> **drivername**¶ – the name of the database backend. This name will correspond to a module in sqlalchemy/databases or a third party plug-in.**username**¶ – The user name.**password**¶ –database password. Is typically a string, but may also be an object that can be stringified with

## Passage 6
- locator: "passage starting '**max_overflow=10**¶ – the number of con' in the stored markdown"

> **max_overflow=10**¶ – the number of connections to allow in connection pool “overflow”, that is connections that can be opened above and beyond the pool_size setting, which defaults to five. this is only used with`QueuePool`

## Passage 7
- locator: "passage starting 'The advantage of using the query string ' in the stored markdown"

> The advantage of using the query string is that additional DBAPI options may be specified in configuration files in a manner that’s portable to the DBAPI specified in the URL. The specific parameters passed through at this level vary by SQLAlchemy dialect. Some dialects pass all arguments through as strings, while others will parse for specific datatypes and move parameters to different places, such as into driver-level DSNs and connect strings. As per-dialect behavior in this area currently varies, the dialect documentation should be consulted for the specific dialect in use to see if particular parameters are supported at this level.

## Passage 8
- locator: "passage starting 'instance. If non-None, this pool will be' in the stored markdown"

> instance. If non-None, this pool will be used directly as the underlying connection pool for the engine, bypassing whatever connection parameters are present in the URL argument. For information on constructing connection pools manually, see Connection Pooling.**poolclass=None**¶ – a`Pool`

## Passage 9
- locator: "passage starting '**isolation_level**¶ –optional string na' in the stored markdown"

> **isolation_level**¶ –optional string name of an isolation level which will be set on all new connections unconditionally. Isolation levels are typically some subset of the string names

## Passage 10
- locator: "passage starting ', where it may be used to create multipl' in the stored markdown"

> , where it may be used to create multiple engines with different isolation levels that share a common connection pool and dialect.Changed in version 2.0: The

## Claim

SQLAlchemy engines are created from a URL with pooling options, and are the connection factory for the ORM.

## Stop

Nothing about testing fixtures.
