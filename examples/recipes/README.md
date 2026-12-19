# Framework recipes

Each recipe runs against a real PostgreSQL server started by `get_server()`. The server is a throwaway cluster that is deleted when the recipe returns. Every recipe is covered by `tests/test_recipes.py`, which skips a recipe when its framework is not installed.

**SQLAlchemy** (`sqlalchemy_app.py`) builds an engine from `pg.get_uri(driver="psycopg2")`, creates a `notes` table with SQLAlchemy Core, inserts two rows and reads them back in order. Run it with `uv run --extra test pytest tests/test_recipes.py -k sqlalchemy`.

**Alembic** (`alembic_env/`) is a minimal migration environment. `run.py` builds an Alembic `Config` pointing at the embedded server and calls `command.upgrade(config, "head")`. `env.py` reads the URL from the config in online mode, and `versions/0001_create_notes.py` creates the `notes` table. Run it with `-k alembic`.

**Django** (`django_settings.py`) returns a `DATABASES` dict for `django.db.backends.postgresql`, filled from `pg.env()`. The test runs Django in a subprocess so that `settings.configure()` does not leak into other tests, then executes `select 1` through `django.db.connection`. Run it with `-k django`.

**FastAPI** (`fastapi_app.py`) starts `get_server()` in its lifespan, stores a SQLAlchemy engine on `app.state`, and serves `GET /notes/count` as `{"count": N}`. The test wraps the app in `TestClient` as a context manager so the lifespan runs. Run it with `-k fastapi`.

**Extensions** (`extensions/`) holds one recipe per bundled PostgreSQL extension, each a directory with a `README.md` that explains the extension and the recipe, and a commented `recipe.py` whose `run(pg, database)` does a small real task and asserts on the result. `tests/test_extension_recipes.py` runs them all and fails if a bundled extension has no recipe. Run one with `pytest tests/test_extension_recipes.py -k pg_trgm`.

## Running one on its own

Every `recipe.py` is a script as well as a `run(pg, database)` function: it
imports what it uses and, under `if __name__ == '__main__'`, starts a throwaway
server (honouring its own `PRELOAD` and `CONFIG`), creates a database and calls
`run`. So a single recipe needs nothing but the package:

```bash
python examples/recipes/extensions/age/recipe.py
```
