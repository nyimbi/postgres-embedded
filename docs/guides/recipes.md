# Framework recipes

Recipes for SQLAlchemy, Alembic, Django and FastAPI are in
[`examples/recipes`](https://github.com/nyimbi/postgres-embedded/tree/main/examples/recipes).
Each runs against a real server started by `get_server()`, and
`tests/test_recipes.py` covers each one. SQLAlchemy takes its URL from the server:

```python
engine = sqlalchemy.create_engine(pg.get_uri(driver="psycopg2"))
```

Django builds `DATABASES` from `pg.env()`:

```python
env = pg.env()
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env["PGDATABASE"],
        "USER": env["PGUSER"],
        "PASSWORD": env.get("PGPASSWORD", ""),    # PGPASSWORD may be absent
        "HOST": env["PGHOST"],
        "PORT": env["PGPORT"],
    }
}
```

The Alembic environment reads its URL from the Alembic config, and the FastAPI
app starts `get_server()` in its lifespan. Run the recipe tests with
`uv run --extra test pytest tests/test_recipes.py -k sqlalchemy` (or `alembic`,
`django`, `fastapi`).
