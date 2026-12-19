# src-pg-auth-password

- title: PostgreSQL documentation: Password Authentication
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/auth-password.html
- fetched: 2026-12-18
- sha256: d119aaaf1f857df10ba1a58a88521fa7b840a6af1476f47ba9bbf6192ab9e841
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting '. If no password has been set up for a u' in the stored markdown"

> . If no password has been set up for a user, the stored password is null and password authentication will always fail for that user.The availability of the different password-based authentication methods depends on how a user's password on the server is encrypted (or hashed, more accurately). This is controlled by the configuration parameter password_encryption at the time the password is set. If a password was encrypted using the `scram-sha-256`

## Passage 2
- locator: "passage starting 'performs SCRAM-SHA-256 authentication, a' in the stored markdown"

> performs SCRAM-SHA-256 authentication, as described in RFC 7677. It is a challenge-response scheme that prevents password sniffing on untrusted connections and supports storing passwords on the server in a cryptographically hashed form that is thought to be secure.

## Passage 3
- locator: "passage starting 'system catalog. Passwords can be managed' in the stored markdown"

> system catalog. Passwords can be managed with the SQL commands CREATE ROLE and ALTER ROLE, e.g., ** CREATE ROLE foo WITH LOGIN PASSWORD 'secret'**, or the psql command

## Claim

PostgreSQL supports SCRAM-SHA-256 password authentication, a challenge-response scheme that resists password sniffing and stores hashed passwords.

## Stop

Nothing about connection pooling, TLS termination or the wrapper API.
