# cibuildwheel¶

Python wheels are great. Building them across **Mac, Linux, Windows**, on **multiple versions of Python**, is not.

`cibuildwheel`

is here to help. `cibuildwheel`

runs on your CI server - currently it supports GitHub Actions, Azure Pipelines, CircleCI, and GitLab CI - and it builds and tests your wheels across all of your platforms.

## What does it do?¶

While cibuildwheel itself requires a recent Python version to run (we support the last three releases), it can target the following versions to build wheels:

| macOS Intel | macOS Apple Silicon | Windows 64bit | Windows 32bit | Windows Arm64 | manylinux musllinux x86_64 |
manylinux musllinux i686 |
manylinux musllinux aarch64 |
manylinux musllinux ppc64le |
manylinux musllinux s390x |
manylinux musllinux armv7l |
Android | iOS | Pyodide | |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CPython 3.9 | ✅ | ✅ | ✅ | ✅ | ✅2 |
✅ | ✅ | ✅ | ✅ | ✅ | ✅4 |
N/A | N/A | N/A |
| CPython 3.10 | ✅ | ✅ | ✅ | ✅ | ✅2 |
✅ | ✅ | ✅ | ✅ | ✅ | ✅4 |
N/A | N/A | N/A |
| CPython 3.11 | ✅ | ✅ | ✅ | ✅ | ✅2 |
✅ | ✅ | ✅ | ✅ | ✅ | ✅4 |
N/A | N/A | N/A |
| CPython 3.12 | ✅ | ✅ | ✅ | ✅ | ✅2 |
✅ | ✅ | ✅ | ✅ | ✅ | ✅4 |
N/A | N/A | ✅3 |
| CPython 3.13 | ✅ | ✅ | ✅ | ✅ | ✅2 |
✅ | ✅ | ✅ | ✅ | ✅ | ✅4 |
✅ | ✅ | ✅ |
| CPython 3.14 | ✅ | ✅ | ✅ | ✅ | ✅2 |
✅ | ✅ | ✅ | ✅ | ✅ | ✅4 |
✅ | ✅ | ✅ |
| CPython 3.15 | ✅ | ✅ | ✅ | ✅ | ✅2 |
✅ | ✅ | ✅ | ✅ | ✅ | ✅4 |
✅ | ✅ | ✅ |
| PyPy 3.9 v7.3 | ✅ | ✅ | ✅ | N/A | N/A | ✅1 |
✅1 |
✅1 |
N/A | N/A | N/A | N/A | N/A | N/A |
| PyPy 3.10 v7.3 | ✅ | ✅ | ✅ | N/A | N/A | ✅1 |
✅1 |
✅1 |
N/A | N/A | N/A | N/A | N/A | N/A |
| PyPy 3.11 v8.0 | ✅ | ✅ | ✅ | N/A | N/A | ✅1 |
✅1 |
✅1 |
N/A | N/A | N/A | N/A | N/A | N/A |
| PyPy 3.12 v8.0 | ✅ | ✅ | ✅ | N/A | N/A | ✅1 |
✅1 |
✅1 |
N/A | N/A | N/A | N/A | N/A | N/A |
| GraalPy 3.12 v25.0 | ✅ | ✅ | ✅ | N/A | N/A | ✅1 |
N/A | ✅1 |
N/A | N/A | N/A | N/A | N/A | N/A |
| GraalPy 3.13 v25.3 | N/A | ✅ | ✅ | N/A | N/A | ✅1 |
N/A | ✅1 |
N/A | N/A | N/A | N/A | N/A | N/A |

**1** PyPy & GraalPy are only supported for manylinux wheels.

**2** Windows arm64 support is experimental.

**3** Not supported on PyPI, uses old `pyodide`

tag instead of `pyemscripten`

. Requires `pyodide-eol`

`enable`

.

**4** manylinux armv7l support is experimental. As there are no RHEL based image for this architecture, it's using an Ubuntu based image instead.

- Builds manylinux, musllinux, macOS, Windows, pyemscripten, iOS, and Android wheels
- Supports CPython, PyPy, and GraalPy
- Works on GitHub Actions, Azure Pipelines, CircleCI, and GitLab CI
- Bundles shared library dependencies on Linux through auditwheel, macOS through delocate, and Windows through delvewheel
- Runs your library's tests against the wheel-installed version of your library

See the cibuildwheel 1 documentation if you need to build unsupported versions of Python, such as Python 2.

## Usage¶

`cibuildwheel`

runs inside a CI service. Supported platforms depend on which service you're using:

| Linux | macOS | Windows | Linux ARM | macOS ARM | Windows ARM | Android | iOS | Pyodide | |
|---|---|---|---|---|---|---|---|---|---|
| GitHub Actions | ✅ | ✅ | ✅ | ✅ | ✅ | ✅2 |
✅4 |
✅3 |
✅ |
| Azure Pipelines | ✅ | ✅ | ✅ | ✅ | ✅2 |
✅4 |
✅3 |
✅5 |
|
| CircleCI | ✅ | ✅ | ✅ | ✅ | ✅ | ✅45 |
✅35 |
✅5 |
|
| GitLab CI | ✅ | ✅ | ✅ | ✅1 |
✅ | ✅45 |
✅35 |
✅5 |

**1** Requires emulation, distributed separately. Other services may also support Linux ARM through emulation or third-party build hosts, but these are not tested in our CI.

**2** Uses cross-compilation. It is not possible to test `arm64`

on this CI platform.

**3** Requires a macOS runner; runs tests on the simulator for the runner's architecture.

**4** Building for Android requires the runner to be Linux x86_64, macOS ARM64 or macOS x86_64. Testing has additional requirements.

**5** Builds may work, but are untested in cibuildwheel's CI.

To get started, head over to the setup guide.

## How it works¶

This diagram summarises the steps that cibuildwheel takes on each platform to build your package's wheels.

This isn't exhaustive, for a full list of the things cibuildwheel can do, check the options page.

A note on security

Building and testing wheels executes arbitrary code from your project and its dependencies. Although cibuildwheel uses OCI containers and Pyodide for some builds, these provide no security guarantees - the code you're building and testing has full access to the environment that's invoking cibuildwheel.

If you cannot trust all the code that's pulled in, maintain good security hygiene: keep the job that builds distributions separate from the job that uploads them to PyPI, handle secrets and credentials with care and rotate them regularly, and follow the principle of least privilege when granting permissions. Do not store sensitive data on CI runners.