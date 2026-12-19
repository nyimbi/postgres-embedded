# src-gh-search-pgbackrest-restore

- title: GitHub issue search - pgBackRest restore verification
- publisher: pgBackRest users
- url: https://api.github.com/search/issues?q=repo:pgbackrest/pgbackrest+restore+verify
- fetched: 2026-12-19
- sha256: e0a9af88a0c5c483d063f463aac59982e85d2feba781fd7866cad3235c099bdb
- conversion: GitHub search API JSON rendered to markdown

## Passage 1
- locator: "issue #773 body, first line"

> ### #773 restore "dry-run"

## Passage 2
- locator: "issue #2877 title"

> ### #2877 SFTP repo: restore fails with libssh2 error [-9]/[-37] (TIMEOUT/EAGAIN) on long restores — not covered by #2793's stale-connection reconnect fix

## Passage 1
- locator: "issue body line selected from the rendered markdown"

> - Database/client hosts (repo2 is accessed from here): Ubuntu 22.04.5 LTS (Jammy Jellyfish), kernel 5.15.0-161-generic, x86_64

## Passage 2
- locator: "issue body line selected from the rendered markdown"

> - Repository host (repo2, SFTP server): Windows Server, OpenSSH Server OpenSSH_for_Windows_9.5p2, LibreSSL 3.8.2 (in-box Microsoft Feature-on-Demand, confirmed native 64-bit, C:\Windows\System32\OpenSSH\sshd.exe)

## Claim

pgBackRest users ask for a restore dry-run and hit restore failures, evidence that restore verification is a real user pain.

## Stop

Five search results: a signal, not a frequency.
