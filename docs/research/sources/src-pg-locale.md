# src-pg-locale

- title: PostgreSQL documentation: Locale Support
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/locale.html
- fetched: 2026-12-18
- sha256: 5f49b3eff8ee1d5e54558072a94d26283bb0f1414d95b2d5098a92e2714aacdb
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: keyword 'builtin' or 'C.UTF-8' selected from the stored markdown

> Note that the locale behavior of the server is determined by the environment variables seen by the server, not by the environment of any client. Therefore, be careful to configure the correct locale settings before starting the server. A consequence of this is that if client and server are set up in different locales, messages might appear in different languages depending on where they originated.

## Passage 2
- locator: keyword 'builtin' or 'C.UTF-8' selected from the stored markdown

> Maintaining catalogs of message translations requires the on-going efforts of many volunteers that want to see PostgreSQL speak their preferred language well. If messages in your language are currently not available or not fully translated, your assistance would be appreciated. If you want to help, refer to Chapter 56 or write to the developers' mailing list.

## Claim

The builtin locale provider with C.UTF-8 collates by code point with PostgreSQL's own tables, so sort order does not depend on libc.

## Stop

Nothing about indexes or upgrades.
