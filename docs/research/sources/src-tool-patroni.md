# src-tool-patroni

- title: Patroni README
- publisher: the project's maintainers
- url: https://github.com/patroni/patroni
- fetched: 2026-12-18
- sha256: 5d1fcbcbcadc076aeaa7d17f947b45afee044eba4fa4dbe659ed9760f3a683bd
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'Patroni is a Python template for buildin' in the stored markdown"

> Patroni is a Python template for building PostgreSQL high availability (HA) clusters. It supports several distributed configuration stores, including ZooKeeper, etcd, Consul, and Kubernetes.

## Passage 2
- locator: "passage starting ', allowing up to five parallel REST API ' in the stored markdown"

> , allowing up to five parallel REST API requests. Note that requests involving SQL queries are effectively serialized because a single database connection is used, so increasing this value typically provides no benefit.

## Claim

Patroni is a PostgreSQL HA template using a distributed configuration store for leader election and failover.

## Stop

Nothing about single-node embedding.
