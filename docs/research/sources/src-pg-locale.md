# src-pg-locale

- title: PostgreSQL documentation: Locale Support
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/locale.html
- fetched: 2026-12-18
- sha256: 5f49b3eff8ee1d5e54558072a94d26283bb0f1414d95b2d5098a92e2714aacdb
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'Note that the locale behavior of the ser' in the stored markdown"

> Note that the locale behavior of the server is determined by the environment variables seen by the server, not by the environment of any client. Therefore, be careful to configure the correct locale settings before starting the server. A consequence of this is that if client and server are set up in different locales, messages might appear in different languages depending on where they originated.

## Passage 2
- locator: "passage starting 'Maintaining catalogs of message translat' in the stored markdown"

> Maintaining catalogs of message translations requires the on-going efforts of many volunteers that want to see PostgreSQL speak their preferred language well. If messages in your language are currently not available or not fully translated, your assistance would be appreciated. If you want to help, refer to Chapter 56 or write to the developers' mailing list.

## Passage 3
- locator: "passage starting ', and the behavior is based on Unicode. ' in the stored markdown"

> , and the behavior is based on Unicode. The collation uses the code point values only. The regular expression character classes are based on the "POSIX Compatible" semantics, and the case mapping is the "simple" variant.

## Passage 4
- locator: "§ Locale Providers, builtin paragraph (md lines 166-184)"

> `builtin`
> 
> The `builtin`
> 
> provider uses built-in operations. Only the `C`
> 
> , `C.UTF-8`
> 
> , and `PG_UNICODE_FAST`
> 
> locales are supported for this provider.
> 
> The `C`
> 
> locale behavior is identical to the `C`
> 
> locale in the libc provider. When using this locale, the behavior may depend on the database encoding.
> 
> The `C.UTF-8`

## Claim

The builtin locale provider with C.UTF-8 collates by code point with PostgreSQL's own tables, so sort order does not depend on libc.

## Stop

Nothing about indexes or upgrades.
