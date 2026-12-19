# src-issues-pgserver
- title: orm011/pgserver issue tracker (GitHub API)
- publisher: pgserver users and maintainer
- url: https://github.com/orm011/pgserver/issues
- fetched: 2026-12-18
- sha256: 1838420655a59e69e373aa1e933113c788f34db9a4d09b23ddecfd936c9e07e0
- conversion: GitHub REST API JSON rendered to markdown
- locator: "issue body, quoted verbatim from the rendered markdown"
- locator: "issue body, quoted verbatim from the rendered markdown"
- locator: "issue body, quoted verbatim from the rendered markdown"
- locator: "issue header selected from the rendered markdown"

## Passage 1
- locator: "passage starting 'Thanks for this incredible work on helpi' in the stored markdown"

> Thanks for this incredible work on helping me circumvent the sudo privilege and giving me a quick start to use

## Passage 2
- locator: "passage starting "I'm running into an issue where pgserver" in the stored markdown"

> I'm running into an issue where pgserver fails to start for unprivileged users on RHEL 9. Upon server setup it will fail with `PermissionError: [Errno 13]: Permission denied: b'/run/user/0/python_PostgresServer'`.

## Passage 3
- locator: "passage starting "Failed postgres command (1, ['/Users/mic" in the stored markdown"

> Failed postgres command (1, ['/Users/michaelhonaker/.pyenv/versions/wdu-2.0/lib/python3.11/site-packages/pgserver/pginstall/bin/initdb', '-D', '/private/var/folders/bl/7bs4d4z53blc6y7pn118vs780000gn/T/tmpvomlgq3v', '--auth=trust', '--auth-local=trust', '--encoding=utf8', '-U', 'postgres']) with kwargs: `{'user': None}`:

## Passage 4
- locator: "passage starting '### #5 Customize location of runtime dir' in the stored markdown"

> ### #5 Customize location of runtime dir

## Passage 5
- locator: "passage starting "I'm running into an issue where pgserver" in the stored markdown"

> I'm running into an issue where pgserver fails to start for unprivileged users on RHEL 9. Upon server setup it will fail with `PermissionError: [Errno 13]: Permission denied: b'/run/user/0/python_PostgresServer'`. I believe this is due to platformdirs incorrectly resolving a directory and not the fault of pgserver. I can workaround by running under my user `$ export XDG_RUNTIME_DIR=/home/admin`, but I would like to eliminate the need for this, possibly by using the 'env' parameter of subprocess.run() which spawns the PG server.

## Passage 6
- locator: "passage starting "Command '['/Users/michaelhonaker/.pyenv/" in the stored markdown"

> Command '['/Users/michaelhonaker/.pyenv/versions/wdu-2.0/lib/python3.11/site-packages/pgserver/pginstall/bin/initdb', '-D', '/private/var/folders/bl/7bs4d4z53blc6y7pn118vs780000gn/T/tmpvomlgq3v', '--auth=trust', '--auth-local=trust', '--encoding=utf8', '-U', 'postgres']' returned non-zero exit status 1.

## Passage 7
- locator: "issue header selected from the rendered markdown"

> ### #2 Set utf8 as default encoding for new databases

## Passage 8
- locator: "issue header selected from the rendered markdown"

> ### #11 Windows builds are broken

## Passage 9
- locator: "passage starting '### #6 Failed to start on intel mac runn' in the stored markdown"

> ### #6 Failed to start on intel mac running 14.4

## Passage 10
- locator: "issue header selected from the rendered markdown"

> ### #7 support python 3.13

## Passage 11
- locator: "issue header selected from the rendered markdown"

> ### #8 Support choosing specific port when running get_server()

## Passage 12
- locator: "issue #7 body"

> Hello! Would it be possible to run pgserver with Python 3.13?

## Claim

pgserver users report start failures on macOS 14 and unprivileged RHEL 9, missing Python 3.13 support, port choice, and a vector extension that does not create; one user thanks the project for circumventing sudo.

## Stop

Issue bodies only (no comments): resolution and frequency are not established.
