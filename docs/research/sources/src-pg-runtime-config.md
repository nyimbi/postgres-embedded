# src-pg-runtime-config

- title: PostgreSQL documentation: Connection Settings
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/runtime-config-connection.html
- fetched: 2026-12-18
- sha256: 0434d7ddb1c90af6c9992667e8a6b917f5af592ed06c690d9efd7981eecd00bc
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'unix_socket_directories' selected from the stored markdown (passage 1)"

> This parameter is irrelevant on systems, notably Solaris as of Solaris 10, that ignore socket permissions entirely. There, one can achieve a similar effect by pointing `unix_socket_directories`

## Passage 2
- locator: "keyword 'unix_socket_directories' selected from the stored markdown (passage 2)"

> ) #Specifies the directory of the Unix-domain socket(s) on which the server is to listen for connections from client applications. Multiple sockets can be created by listing multiple directories separated by commas. Whitespace between entries is ignored; surround a directory name with double quotes if you need to include whitespace or commas in the name. An empty value specifies not listening on any Unix-domain sockets, in which case only TCP/IP sockets can be used to connect to the server.

## Claim

unix_socket_directories sets where the server creates its Unix-domain sockets, allowing several servers to share a host.

## Stop

Nothing about cleaning up orphan socket directories.
