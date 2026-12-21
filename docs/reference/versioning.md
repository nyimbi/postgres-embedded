# Versioning and releases

The version mirrors the bundled PostgreSQL: `MAJOR.MINOR` are PostgreSQL's, the
third number counts this package's own releases of that PostgreSQL version.
The tree now bundles PostgreSQL 19.0, so its release number is 19.0.x (the
declared version in `pyproject.toml` is set by the owner at release time). A new
PostgreSQL minor resets the third number; a new major means a data upgrade (see
the production guide).

Each `v*` tag builds the six wheels and attaches them to a
[GitHub release](https://github.com/nyimbi/postgres-embedded/releases). PyPI
publication waits on a trusted publisher being registered for this repository;
`pip install postgres-embedded` resolves nothing until then. The project is
alpha: the API is still being shaped by its first users.
