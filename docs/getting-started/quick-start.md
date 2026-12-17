# Quick start

A throwaway cluster, created under the system temp directory and deleted when
the block exits:

```python
with postgres_embedded.get_server() as pg:
    ...
```

A persistent cluster, created on first use and stopped (not deleted) on exit:

```python
with postgres_embedded.get_server("/var/lib/myapp/pgdata") as pg:
    ...
```

Talk to it with whatever you already use:

```python
import sqlalchemy
engine = sqlalchemy.create_engine(pg.get_uri(driver="psycopg2"))

import psycopg
with psycopg.connect(pg.get_uri()) as conn:
    conn.execute("select 1")
```

Or without a driver at all:

```python
pg.psql("create table t (id int, name text)", on_error_stop=True)
pg.rows("select * from t")                 # [{'id': 1, 'name': 'a'}, ...]
```
