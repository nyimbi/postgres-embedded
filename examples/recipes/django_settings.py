"""Django DATABASES settings built from an embedded PostgreSQL server."""


def database_settings(pg) -> dict:
    env = pg.env()
    return {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": env["PGDATABASE"],
            "USER": env["PGUSER"],
            "PASSWORD": env.get("PGPASSWORD", ""),
            "HOST": env["PGHOST"],
            "PORT": env["PGPORT"],
        }
    }
