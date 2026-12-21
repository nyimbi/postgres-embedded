# Install

PyPI publication is pending (see [Versioning and releases](../reference/versioning.md)).
Until then, download the wheel for your platform from
[GitHub Releases](https://github.com/nyimbi/postgres-embedded/releases):

```console
pip install postgres_embedded-<version>-py3-none-macosx_11_0_arm64.whl
```

One wheel per platform, tagged `py3-none-<platform>`, so it works on every
CPython from 3.9 up without a per-version build.

| Platform | Wheel tag | Minimum OS | Download | Installed | CI coverage |
|---|---|---|---|---|---|
| Linux x86_64 | `manylinux_2_28_x86_64` | glibc 2.28 | 25.4 MB | 75 MB | full suite |
| Linux aarch64 | `manylinux_2_28_aarch64` | glibc 2.28 | 24.7 MB | 96 MB | full suite |
| Linux armv7l | `manylinux_2_31_armv7l` | glibc 2.31 | 23.0 MB | 64 MB | smoke test only |
| macOS arm64 | `macosx_11_0_arm64` | macOS 11 | 21.9 MB | 71 MB | full suite, plus a real 17 to 18 upgrade |
| macOS x86_64 | `macosx_11_0_x86_64` | macOS 11 | 23.2 MB | 69 MB | full suite |
| Windows AMD64 | `win_amd64` | 64-bit Windows | 32.4 MB | 98 MB | full suite |

Download sizes are the v18.6.3 release assets. Installed sizes are what CI
measured in a fresh venv, which is what an image layer costs. The Linux tags
name the manylinux image each wheel was built in, so pip refuses a wheel on an
older glibc instead of installing one that fails when the server loads. Alpine
and other musl systems are not supported; use a glibc base image.

Runtime dependencies are `fasteners`, `platformdirs` and `psutil`. Two extras
exist:

- `[connect]` adds psycopg 3, for `pg.connect()`, `pg.execute()` and the
  `pg_conn` fixture (psycopg2 works too if it is already installed);
- `[test]` adds pytest, pytest-timeout, psycopg2, SQLAlchemy and
  sqlalchemy-utils, for this repository's own suite.

## Installing from git

Installing from git works:

```bash
pip install "git+https://github.com/nyimbi/postgres-embedded@main"
```

The binaries (`src/postgres_embedded/pginstall/`, about 90 MB and different per
platform) are a build artifact that git does not hold. When pip builds the
package from a tree without them, the build downloads the release wheel for your
platform from GitHub Releases, checks every file against that wheel's `RECORD`,
and unpacks `pginstall` into the install. It takes a few seconds on a normal
connection. The version in `pyproject.toml` names the release whose binaries are
fetched. When that release does not exist yet (a branch ahead of the last
release), the newest release is used if its PostgreSQL version (for example
18.6) matches, and the build fails otherwise. Tags from 18.6.5 on can be pinned
(`@v18.6.5`); older tags predate this and still install the Python layer alone.

Two environment variables change this:

- `POSTGRES_EMBEDDED_BINARIES_URL` names the wheel to take the binaries from: an
  `https://` URL, a `file://` URL or a path. Use it for a mirror or an offline
  install.
- `POSTGRES_EMBEDDED_NO_FETCH=1` builds the Python layer alone. `get_server()`
  then raises `NotBuiltError` until you run `make` in `pgbuild/` (see
  [Building and developing](../guides/development.md)).

There are prebuilt binaries for the six platforms in the table above. Anywhere
else the build stops with a message that names both variables, rather than
installing a package that cannot start a server.
