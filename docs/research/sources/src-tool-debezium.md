# src-tool-debezium

- title: Debezium README
- publisher: Debezium project
- url: https://github.com/debezium/debezium
- fetched: 2026-12-18
- sha256: 6cbe80b2eb555c5575a454a23f02810c0a5404a58c82e3a7131321dfdb2f1394
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'Debezium is a change data capture (CDC) ' in the stored markdown"

> Debezium is a change data capture (CDC) platform that achieves its durability, reliability, and fault tolerance qualities by reusing Kafka and Kafka Connect. Each connector deployed to the Kafka Connect distributed, scalable, fault tolerant service monitors a single upstream database server, capturing all of the changes and recording them in one or more Kafka topics (typically one topic per database table). Kafka ensures that all of these data change events are replicated and totally ordered, and allows many clients to independently consume these same data change events with little impact on the upstream system. Additionally, clients can stop consuming at any time, and when they restart they resume exactly where they left off. Each client can determine whether they want exactly-once or at-least-once delivery of all data change events, and all data change events for each database/table are delivered in the same order they occurred in the upstream database.

## Passage 2
- locator: "passage starting 'Debezium is an open source project that ' in the stored markdown"

> Debezium is an open source project that provides a low latency data streaming platform for change data capture (CDC). You set up and configure Debezium to monitor your databases, and then your applications consume events for each row-level change made to the database. Only committed changes are visible, so your application doesn't have to worry about transactions or changes that are rolled back. Debezium provides a single model of all change events, so your application does not have to worry about the intricacies of each kind of database management system. Additionally, since Debezium records the history of data changes in durable, replicated logs, your application can be stopped and restarted at any time, and it will be able to consume all of the events it missed while it was not running, ensuring that all events are processed correctly and completely.

## Claim

Debezium captures row-level changes from databases as a log-based change data capture platform.

## Stop

Nothing about PostgreSQL slot retention specifics.
