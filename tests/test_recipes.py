import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

from postgres_embedded import get_server

RECIPES = Path(__file__).resolve().parent.parent / "examples" / "recipes"


def load_recipe(name: str, path: Path | None = None):
    path = path or RECIPES / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_sqlalchemy_recipe():
    pytest.importorskip("sqlalchemy")
    recipe = load_recipe("sqlalchemy_app")
    with get_server(isolated=True) as pg:
        assert recipe.save_and_list(pg) == ["first", "second"]


def test_alembic_recipe():
    pytest.importorskip("alembic")
    recipe = load_recipe("run", RECIPES / "alembic_env" / "run.py")
    with get_server(isolated=True) as pg:
        recipe.upgrade_to_head(pg)
        rows = pg.rows(
            "select column_name from information_schema.columns "
            "where table_name = 'notes' order by ordinal_position"
        )
        assert [row["column_name"] for row in rows] == ["id", "body"]


DJANGO_CHECK = """
import json, sys
import django
from django.conf import settings

settings.configure(DATABASES=json.load(sys.stdin), INSTALLED_APPS=[])
django.setup()
from django.db import connection

with connection.cursor() as cursor:
    cursor.execute("select 1")
    print(cursor.fetchone()[0])
"""


def test_django_recipe():
    pytest.importorskip("django")
    recipe = load_recipe("django_settings")
    with get_server(isolated=True) as pg:
        settings = json.dumps(recipe.database_settings(pg))
        result = subprocess.run(
            [sys.executable, "-c", DJANGO_CHECK],
            input=settings,
            capture_output=True,
            text=True,
            check=True,
        )
    assert result.stdout.strip() == "1"


def test_fastapi_recipe():
    pytest.importorskip("fastapi")
    pytest.importorskip("httpx")
    from fastapi.testclient import TestClient

    recipe = load_recipe("fastapi_app")
    with TestClient(recipe.app) as client:
        response = client.get("/notes/count")
    assert response.status_code == 200
    assert response.json() == {"count": 3}
