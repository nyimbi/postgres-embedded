# src-pg-hba

- title: PostgreSQL documentation: pg_hba.conf
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/auth-pg-hba-conf.html
- fetched: 2026-12-18
- sha256: 8d296254a9e4850592b587a5598bbed42995f91dfbbc1c537af82659ffeff5a0
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'pg_hba' selected from the stored markdown (passage 1)"

> Users sometimes wonder why host names are handled in this seemingly complicated way, with two name resolutions including a reverse lookup of the client's IP address. This complicates use of the feature in case the client's reverse DNS entry is not set up or yields some undesirable host name. It is done primarily for efficiency: this way, a connection attempt requires at most two resolver lookups, one reverse and one forward. If there is a resolver problem with some address, it becomes only that client's problem. A hypothetical alternative implementation that only did forward lookups would have to resolve every host name mentioned in `pg_hba.conf`

## Passage 2
- locator: "keyword 'pg_hba' selected from the stored markdown (passage 2)"

> If a host name is specified (anything that is not an IP address range or a special key word is treated as a host name), that name is compared with the result of a reverse name resolution of the client's IP address (e.g., reverse DNS lookup, if DNS is used). Host name comparisons are case insensitive. If there is a match, then a forward name resolution (e.g., forward DNS lookup) is performed on the host name to check whether any of the addresses it resolves to are equal to the client's IP address. If both directions match, then the entry is considered to match. (The host name that is used in `pg_hba.conf`

## Claim

Client authentication is controlled per connection by pg_hba.conf records (type, database, user, address, method).

## Stop

Nothing about linting policy or default trust exposure.
