# src-sqlancer

- title: SQLancer README
- publisher: SQLancer project
- url: https://github.com/sqlancer/sqlancer
- fetched: 2026-12-18
- sha256: df955e04fc14a374d1c0931773a948ef33d87d13b881c6dc9a56f98650000b92
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting '**Test input generation**: SQLancer impl' in the stored markdown"

> **Test input generation**: SQLancer implements approaches for automatically generating SQL statements. It contains various hand-written SQL generators that operate in multiple phases. First, a database schema is created, which refers to a set of tables and their columns. Then, data is inserted into these tables, along with creating various other kinds of database states such as indexes, views, or database-specific options. Finally, queries are generated, which can be validated using one of multiple result validators (also called*test oracles*) that SQLancer provides. Besides the standard approach of creating the statements in an unguided way, SQLancer also supports a test input-generation approach that is feedback-guided and aims to exercise as many unique query plans as possible based on the intuition that doing so would exercise many interesting behaviors in the database system [ICSE '23].**Test oracles**: A key innovation in SQLancer is that it provides ways to find deep kinds of bugs in DBMSs. As a main focus, it can find logic bugs, which are bugs that cause the DBMS to fetch an incorrect result set (e.g., by omitting a record). We have proposed multiple complementary test oracles such as*Ternary Logic Partitioning (TLP)*[OOPSLA '20],*Non-optimizing Reference Engine Construction (NoREC)*[ESEC/FSE 2020],*Pivoted Query Synthesis (PQS)*[OSDI '20],*Differential Query Plans (DQP)*[SIGMOD '24], and*Constant Optimization Driven Database System Testing (CODDTest)*[SIGMOD '25]. It can also find specific categories of performance issues, which refer to cases where a DBMS could reasonably be expected to produce its result more efficiently using a technique called*Cardinality Estimation Restriction Testing (CERT)*[ICSE '24]. SQLancer can detect unexpected internal errors (e.g., an error that the database is corrupted) by declaring all potential errors that might be returned by a DBMS for a given query. Finally, SQLancer can find crash bugs, which are bugs that cause the DBMS process to terminate. For this, it uses an implicit test oracle.

## Passage 2
- locator: "passage starting '| Differential Query Execution (DQE) | I' in the stored markdown"

> | Differential Query Execution (DQE) | ICSE 2023 | Paper Code | Differential Query Execution (DQE) is a novel and general approach to detect logic bugs in SELECT, UPDATE and DELETE queries. DQE solves the test oracle problem by executing SELECT, UPDATE and DELETE queries with the same predicate φ, and observing inconsistencies among their execution results. For example, if a row that is updated by an UPDATE query with a predicate φ does not appear in the query result of a SELECT query with the same predicate φ, a logic bug is detected in the target DBMS. We append two extra columns to each table in a database to uniquely identify each row and track whether a row has been modified. We further rewrite SELECT and UPDATE queries to identify their accessed rows. DQE supports MySQL. |

## Claim

SQLancer generates SQL and uses test oracles (e.g. ternary logic, differential) to find bugs in database systems.

## Stop

Nothing about Python wrappers.
