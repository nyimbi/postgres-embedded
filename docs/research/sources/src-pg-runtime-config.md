# src-pg-runtime-config
- title: PostgreSQL documentation: Connection Settings
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/runtime-config-connection.html
- fetched: 2026-12-18
- sha256: 0434d7ddb1c90af6c9992667e8a6b917f5af592ed06c690d9efd7981eecd00bc
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'This parameter is irrelevant on systems,' in the stored markdown"
- locator: "passage starting 'This parameter is irrelevant on systems,' in the stored markdown"
- locator: "passage starting 'This parameter is irrelevant on systems,' in the stored markdown"
- locator: "passage starting 'This parameter is irrelevant on systems,' in the stored markdown"
- locator: "passage starting 'This parameter is irrelevant on systems,' in the stored markdown"
- locator: "passage starting 'This parameter is irrelevant on systems,' in the stored markdown"
- locator: "passage starting 'This parameter is irrelevant on systems,' in the stored markdown"

## Passage 1
- locator: "passage starting 'This parameter is irrelevant on systems,' in the stored markdown"

> This parameter is irrelevant on systems, notably Solaris as of Solaris 10, that ignore socket permissions entirely. There, one can achieve a similar effect by pointing `unix_socket_directories`

## Passage 2
- locator: "passage starting ') #Specifies the directory of the Unix-d' in the stored markdown"

> ) #Specifies the directory of the Unix-domain socket(s) on which the server is to listen for connections from client applications. Multiple sockets can be created by listing multiple directories separated by commas. Whitespace between entries is ignored; surround a directory name with double quotes if you need to include whitespace or commas in the name. An empty value specifies not listening on any Unix-domain sockets, in which case only TCP/IP sockets can be used to connect to the server.

## Passage 3
- locator: "passage starting 'When using this setting, CRLs in the spe' in the stored markdown"

> When using this setting, CRLs in the specified directory are loaded on-demand at connection time. New CRLs can be added to the directory and will be used immediately. This is unlike ssl_crl_file, which causes the CRL in the file to be loaded at server start time or when the configuration is reloaded. Both settings can be used together.

## Passage 4
- locator: "passage starting ') #Determines the number of connection “' in the stored markdown"

> ) #Determines the number of connection “slots” that are reserved for connections by PostgreSQL superusers. At most max_connections connections can ever be active simultaneously. Whenever the number of active concurrent connections is at least `max_connections`

## Passage 5
- locator: "passage starting ') #Determines the number of connection “' in the stored markdown"

> ) #Determines the number of connection “slots” that are reserved for connections by roles with privileges of the pg_use_reserved_connections role. Whenever the number of free connection slots is greater than superuser_reserved_connections but less than or equal to the sum of `superuser_reserved_connections`

## Passage 6
- locator: "passage starting ', new connections will be accepted only ' in the stored markdown"

> , new connections will be accepted only for superusers. The connection slots reserved by this parameter are intended as final reserve for emergency use after the slots reserved by reserved_connections have been exhausted.

## Passage 7
- locator: "passage starting 'or fewer connection slots are available,' in the stored markdown"

> or fewer connection slots are available, new connections will be accepted only for superusers.

## Passage 8
- locator: "passage starting ', new connections will be accepted only ' in the stored markdown"

> , new connections will be accepted only for superusers and roles with privileges of `pg_use_reserved_connections`

## Claim

unix_socket_directories sets where the server creates its Unix-domain sockets, allowing several servers to share a host.

## Stop

Nothing about cleaning up orphan socket directories.
