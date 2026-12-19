# src-pg-config-setting
- title: PostgreSQL documentation: Setting Parameters
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/config-setting.html
- fetched: 2026-12-18
- sha256: 2b0286c9655d9a1cd48ef2972c51cd4626292365d00a01c6af55e28c852faac0
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'command could overwrite such changes. Su' in the stored markdown"
- locator: "passage starting 'command could overwrite such changes. Su' in the stored markdown"

## Passage 1
- locator: "passage starting 'command could overwrite such changes. Su' in the stored markdown"

> command could overwrite such changes. Such tools might simply append new settings to the end, or they might choose to remove duplicate settings and/or comments (as `ALTER SYSTEM`

## Passage 2
- locator: "passage starting '. The main server process also propagate' in the stored markdown"

> . The main server process also propagates this signal to all currently running server processes, so that existing sessions also adopt the new values (this will happen after they complete any currently-executing client command). Alternatively, you can send the signal to a single server process directly. Some parameters can only be set at server start; any changes to their entries in the configuration file will be ignored until the server is restarted. Invalid parameter settings in the configuration file are likewise ignored (but logged) during SIGHUP processing.

## Passage 3
- locator: "passage starting 'are applied only when starting a fresh d' in the stored markdown"

> are applied only when starting a fresh database session. They override values obtained from the configuration files or server command line, and constitute defaults for the rest of the session. Note that some settings cannot be changed after server start, and so cannot be set with these commands (or the ones listed below).

## Passage 4
- locator: "passage starting 'Querying this view is similar to using `' in the stored markdown"

> Querying this view is similar to using `SHOW ALL`

## Claim

ALTER SYSTEM writes parameter changes to postgresql.auto.conf, and SIGHUP or pg_reload_conf applies reloadable settings.

## Stop

Nothing about rolling a change back.
