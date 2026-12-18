# Spec and plan: `pip install git+https://...` fetches the binaries

Status: reviewed (v3).

## Goal

`pip install git+https://github.com/nyimbi/postgres-embedded@v18.6.4` yields a
working install. Today it installs the 276 KB Python layer and `get_server()`
raises `NotBuiltError`, because `pginstall/` (about 89 MB, per platform) is a
build artifact that is not in git.

## Behaviour

A build step (`fetch_binaries.py`, driven from `setup.py`) runs whenever a
wheel is built from a tree without `src/postgres_embedded/pginstall/bin/`:

1. Pick the release wheel for this machine from a fixed table:

   | system / machine | wheel platform tag |
   |---|---|
   | Darwin arm64 | `macosx_11_0_arm64` |
   | Darwin x86_64 | `macosx_11_0_x86_64` |
   | Linux x86_64 | `manylinux_2_28_x86_64` |
   | Linux aarch64 | `manylinux_2_28_aarch64` |
   | Linux armv7l, armv8l | `manylinux_2_31_armv7l` |
   | Windows AMD64 | `win_amd64` |

   URL: `https://github.com/nyimbi/postgres-embedded/releases/download/v<version>/postgres_embedded-<version>-py3-none-<tag>.whl`.
2. If that release does not exist (a branch install of an unreleased version),
   use the latest release, but only when its PostgreSQL `major.minor` (the first
   two version components) equals this tree's. Otherwise fail.
3. Download to a temporary file, check every member against the wheel's own
   `RECORD` hashes, then unpack only `postgres_embedded/pginstall/` into the
   build (or, for an editable install, into the source tree), keeping
   executable bits.
4. Nothing to do if `pginstall/bin` already exists (release CI runs `make`
   first, and a developer's checkout has it).

Switches: `POSTGRES_EMBEDDED_BINARIES_URL` names a wheel to use instead (an
`https://` URL, a `file://` URL or a path: mirrors and offline installs);
`POSTGRES_EMBEDDED_NO_FETCH=1` skips the step and builds the Python layer
alone, as before.

Failure (no asset for this platform, network error, hash mismatch, version
mismatch) stops the build with a message that says what was tried and names both
switches. It does not quietly install a package that cannot start a server.

## Trust

The anchor is HTTPS to github.com, the same as installing from the git URL
itself. `RECORD` verification catches truncation and corruption, not a
compromised release. A release checksum file would add little over that and is
not added.

## Acceptance criteria

1. With `POSTGRES_EMBEDDED_BINARIES_URL` set to a fixture wheel, building a
   wheel from a tree without `pginstall` produces a wheel containing the
   fixture's `pginstall` files, with the executable bit kept.
2. A wheel member whose hash differs from `RECORD`, a member path that escapes
   `pginstall/`, a non-HTTPS remote URL, and a wheel of another PostgreSQL
   `major.minor` are each refused with a distinct message.
3. The platform table maps every release asset name in `v18.6.4` and rejects an
   unknown platform.
4. Real network, on macOS arm64: installing this repository by `git+file://`
   into a fresh venv at a version whose release exists gives a venv in which
   `get_server()` runs a query.
5. A tree that already has `pginstall/bin` is not touched; `NO_FETCH=1` skips.
6. Full suite green; docs updated (install page, README, changelog).

## Plan

- `fetch_binaries.py` (repo root, loaded by path like `wheel_tag.py`, listed in
  `MANIFEST.in`): `wheel_name(version, system, machine)`, `wheel_source(version,
  system, machine, env)`, `download(source, dest)`, `unpack(wheel, target,
  expect_version)`, `ensure(root, build_lib, version, editable)`.
- `setup.py`: a `build_py` subclass whose `run()` calls `ensure()` after the
  normal copy; `editable_mode` selects the source tree as the target.
- `tests/test_fetch_binaries.py`: unit tests on a fixture wheel built in the
  test; one end-to-end test that builds a wheel from a copied tree without
  `pginstall` using `pip wheel --no-build-isolation`.
- Docs: install page (replace the "why it is not enough" section), README
  install section, changelog.
- Rollback: one commit; reverting restores the old behaviour.

## Review log

- **v1 to v2 (correctness).** Replaced a GitHub API asset lookup (60 requests
  an hour unauthenticated) with the fixed table and direct download URLs. Added
  the same-`major.minor` rule for the latest-release fallback, since a Python
  layer must not meet binaries from another PostgreSQL. Added editable installs
  (unpack into the source tree, because the package is imported from there).
  Added `RECORD` verification and the "do nothing when `pginstall/bin` exists"
  rule so release CI is untouched.
- **v2 to v3 (robustness, security).** Refuse non-HTTPS remote sources and zip
  members that escape `pginstall/`. Unpack to a temporary directory and move it
  into place, so an interrupted build leaves no half tree. Fail the build rather
  than warn, with both switches named in the message. Put `fetch_binaries.py` in
  `MANIFEST.in` so source distributions carry it.
