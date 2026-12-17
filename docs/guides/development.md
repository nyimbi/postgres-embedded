# Building and developing

```console
git clone https://github.com/nyimbi/postgres-embedded
cd postgres-embedded
make                 # about 20 minutes: a C/C++ toolchain, bison, flex and cmake
pip install -e '.[test,connect]'
pytest tests/ -q     # about 2 minutes, around 190 tests
```

`make` downloads and builds, in order, SQLite, libxml2, json-c, GEOS, PROJ,
PostgreSQL itself, then PostGIS, pgRouting (with Boost headers), h3, pgvector,
AGE and the PGXS extensions, installing everything into
`src/postgres_embedded/pginstall/`. Build-only dependencies stay in
`pgbuild/deps/`; only the shared libraries PostGIS loads at run time (GEOS,
PROJ) and `proj.db` are copied into the shipped tree, with macOS install names
rewritten to `@rpath` so the tree stays relocatable. Binaries are stripped
(and re-signed on macOS arm64).

The last build step, `pgbuild/prune_install.py`, removes extension SQL that can
never run. `PRUNE_MODE` selects how much:

| `PRUNE_MODE` | keeps | effect |
|---|---|---|
| `upgradable` (default) | the install script and every migration that ends at the shipped version | `ALTER EXTENSION ... UPDATE` works from older versions |
| `minimal` | the install script only | saves about 8.6 MB of download; no upgrade paths |
| `full` | everything upstream installs | largest |

Extensions that install *through* a migration chain (`hstore`, `pg_trgm`,
`pg_cron` and most of contrib) keep their whole chain in every mode.

Useful variables and commands:

| | |
|---|---|
| `PG_OLD_BINDIR=/path/to/pg17/bin pytest -k upgrade` | run the real major-upgrade test |
| `python tests/smoke_no_deps.py` | the dependency-free smoke test armv7l runs |
| `make clean` | drop build trees and stale CMake caches |
| `.github/workflows/build-and-test.yml` | the six-target `cibuildwheel` matrix, release and PyPI jobs |

Wheels are not run through `auditwheel repair`, because it would rewrite the
`$ORIGIN` rpaths the relocatable tree depends on. The manylinux tag is set per
target from `PG_MANYLINUX_TAG` instead; it records the build image rather than
being proven by auditwheel.
