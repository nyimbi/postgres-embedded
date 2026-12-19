# src-age-docs
- title: Apache AGE README
- publisher: Apache AGE
- url: https://github.com/apache/age
- fetched: 2026-12-18
- sha256: b41f77d23624a7142bf54a01094f60168cfeff7753aa661a9789dfb5825ac3d8
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"

## Passage 1
- locator: "passage starting 'Apache AGE is an extension for PostgreSQ' in the stored markdown"

> Apache AGE is an extension for PostgreSQL that enables users to leverage a graph database on top of the existing relational databases. AGE is an acronym for A Graph Extension and is inspired by Bitnine's AgensGraph, a multi-model database fork of PostgreSQL. The basic principle of the project is to create a single storage that handles both the relational and graph data model so that the users can use the standard ANSI SQL along with openCypher, one of the most popular graph query languages today. There is a strong need for cohesive, easy-to-implement multi-model databases. As an extension of PostgreSQL, AGE supports all the functionalities and features of PostgreSQL while also offering a graph model to boot.

## Passage 2
- locator: "passage starting '**Powerful**: adds graph database suppor' in the stored markdown"

> **Powerful**: adds graph database support to the already popular PostgreSQL database: PostgreSQL is used by organizations including Apple, Spotify, and NASA.**Flexible**: allows you to perform openCypher queries, which makes complex queries much easier to write. It also enables querying multiple graphs at the same time.**Intelligent**: allows you to perform graph queries that are the basis for many next-level web services such as fraud detection, master data management, product recommendations, identity and relationship management, experience personalization, knowledge management, and more.

## Passage 3
- locator: "passage starting '**Cypher Query**: supports graph query l' in the stored markdown"

> **Cypher Query**: supports graph query language**Hybrid Querying**: enables SQL and/or Cypher**Querying**: enables multiple graphs**Hierarchical**: graph label organization**Property Indexes**: on both vertices(nodes) and edges**Full PostgreSQL**: supports PG features

## Passage 4
- locator: "passage starting 'Apache AGE Viewer is a user interface fo' in the stored markdown"

> Apache AGE Viewer is a user interface for Apache AGE that provides visualization and exploration of data. This web visualization tool allows users to enter complex graph queries and explore the results in graph and table forms. Apache AGE Viewer is enhanced to proceed with extensive graph data and discover insights through various graph algorithms. Apache AGE Viewer will become a graph data administration and development platform for Apache AGE to support multiple relational databases: https://github.com/apache/age-viewer.

## Passage 5
- locator: "passage starting '), every statement commits automatically' in the stored markdown"

> ), every statement commits automatically, so this is never noticed. In a non-autocommit client, the first statement you run implicitly opens a transaction that stays open until you call `commit()`

## Passage 6
- locator: "passage starting 'To create a graph, use the create_graph ' in the stored markdown"

> To create a graph, use the create_graph function located in the ag_catalog namespace.

## Passage 7
- locator: "passage starting "`cypher('g', $$ CREATE (:L {...}) $$)` |" in the stored markdown"

> `cypher('g', $$ CREATE (:L {...}) $$)` |

## Passage 8
- locator: "passage starting 'Refer to our latest Apache AGE documenta' in the stored markdown"

> Refer to our latest Apache AGE documentation to learn about installation, features, built-in functions, and Cypher queries.

## Passage 9
- locator: "passage starting 'v3 or JDBC — you must understand how Pos' in the stored markdown"

> v3 or JDBC — you must understand how PostgreSQL's transaction semantics apply to AGE's setup and DDL-like functions. Otherwise, you may see graphs or labels that appear to be created successfully, but are not visible from new connections.

## Passage 10
- locator: "passage starting 'This is **not** a bug in AGE — it is sta' in the stored markdown"

> This is **not** a bug in AGE — it is standard PostgreSQL behavior. AGE's DDL-like functions write to the catalog, and catalog writes only become visible to other sessions after the enclosing transaction is committed.

## Passage 11
- locator: "passage starting 'If an AGE call creates, drops, or modifi' in the stored markdown"

> If an AGE call creates, drops, or modifies a graph, label, vertex, edge, or property, it is a

## Claim

Apache AGE adds graph database capabilities (openCypher) to PostgreSQL.

## Stop

Nothing about performance or locking.
