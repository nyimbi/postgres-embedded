# Install

PyPI publication is pending (see [Versioning and releases](../reference/versioning.md)).
Until then, download the wheel for your platform from
[GitHub Releases](https://github.com/nyimbi/postgres-embedded/releases):

```console
pip install postgres_embedded-18.6.4-py3-none-macosx_11_0_arm64.whl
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

## Why `pip install git+https://...` is not enough

The binaries live in `src/postgres_embedded/pginstall/`, a build artifact that
is not committed (about 89 MB, and different per platform). Installing from git
gives you the 276 KB Python layer alone, and `get_server()` then raises
`NotBuiltError: PostgreSQL binaries are missing`. Use a release wheel, or build
from source as described in [Building and developing](../guides/development.md).
