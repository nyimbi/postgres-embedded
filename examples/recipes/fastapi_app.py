"""FastAPI app whose lifespan starts an embedded PostgreSQL server."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from sqlalchemy import Column, Integer, MetaData, Table, Text, create_engine, func, insert, select

from postgres_embedded import get_server

metadata = MetaData()
notes = Table(
    "notes",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("body", Text, nullable=False),
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    with get_server() as pg:
        engine = create_engine(pg.get_uri(driver="psycopg2"))
        metadata.create_all(engine)
        with engine.begin() as conn:
            conn.execute(insert(notes), [{"body": b} for b in ("a", "b", "c")])
        app.state.engine = engine
        try:
            yield
        finally:
            engine.dispose()


app = FastAPI(lifespan=lifespan)


@app.get("/notes/count")
def count_notes(request: Request) -> dict[str, int]:
    with request.app.state.engine.connect() as conn:
        return {"count": conn.execute(select(func.count()).select_from(notes)).scalar_one()}
