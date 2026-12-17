# Versioning and releases

The version mirrors the bundled PostgreSQL: `MAJOR.MINOR` are PostgreSQL's, the
third number counts this package's own releases of that PostgreSQL version.
18.6.4 is the fourth packaging of PostgreSQL 18.6. A new PostgreSQL minor
resets it; a new major means a data upgrade (see above).

Each `v*` tag builds the six wheels and attaches them to a
[GitHub release](https://github.com/nyimbi/postgres-embedded/releases). PyPI
publication waits on a trusted publisher being registered for this repository;
`pip install postgres-embedded` resolves nothing until then. The project is
alpha: the API is still being shaped by its first users.
