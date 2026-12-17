"""SQLAlchemy Core on an embedded PostgreSQL server."""

from sqlalchemy import Column, Integer, MetaData, String, Table, create_engine, insert, select

metadata = MetaData()
notes = Table(
    "notes",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("body", String, nullable=False),
)


def save_and_list(pg) -> list[str]:
    engine = create_engine(pg.get_uri(driver="psycopg2"))
    try:
        metadata.create_all(engine)
        with engine.begin() as conn:
            conn.execute(insert(notes), [{"body": "first"}, {"body": "second"}])
        with engine.connect() as conn:
            return list(conn.execute(select(notes.c.body).order_by(notes.c.id)).scalars())
    finally:
        engine.dispose()
