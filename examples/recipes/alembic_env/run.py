"""Run this Alembic environment against an embedded PostgreSQL server."""

from pathlib import Path

from alembic import command
from alembic.config import Config

ENV_DIR = Path(__file__).resolve().parent


def upgrade_to_head(pg) -> None:
    config = Config()
    config.set_main_option("script_location", str(ENV_DIR))
    config.set_main_option("sqlalchemy.url", pg.get_uri(driver="psycopg2"))
    command.upgrade(config, "head")
