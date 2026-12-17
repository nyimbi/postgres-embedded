# Authentication and network exposure

The default is `trust`: anyone who can open the socket is superuser. That suits
a laptop or a test suite, and nothing shared. Password authentication needs
the superuser password at `initdb` time:

```python
import os

with postgres_embedded.get_server(
    "/srv/app/pgdata",
    auth="scram-sha-256",
    password=os.environ["PG_SUPERUSER_PASSWORD"],
) as pg:
    pg.create_user("app", password=os.environ["PG_APP_PASSWORD"], createdb=True)
    pg.add_hba_entry(address="127.0.0.1/32", method="scram-sha-256")
    pg.hba_lines()[-1]     # 'host all all 127.0.0.1/32 scram-sha-256'
    pg.set_password("app", "rotated")
```

`get_uri()`, `get_dsn()` and `env()` include the password, so tools and drivers
work unchanged. Passwords reach `initdb` through a temporary `0600` file and
`ALTER ROLE` as a psql variable, never on a command line or interpolated into
SQL.

This build is compiled without OpenSSL, so every TCP connection is plaintext.
Binding `host=` to anything beyond loopback while `auth` is `trust` logs a
warning, because anything that can reach the port is then superuser over an
unencrypted connection. Keep the server on the socket or on loopback; if other
hosts must reach it, put a TLS-terminating proxy or an SSH tunnel in front.
