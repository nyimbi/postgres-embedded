"""pg_prewarm: load a relation's pages into the buffer cache.

Use it after a restart to warm a hot table and its indexes before traffic
arrives, so the first requests do not pay for cold reads from disk.
"""


def run(pg, database):
    pg.create_extension('pg_prewarm', database=database)
    pg.psql("""
        create table hot (id int, body text);
        insert into hot select g, repeat('x', 200) from generate_series(1, 10000) g;
        create index hot_id on hot (id);
    """, database=database)

    table_blocks = pg.rows("select pg_prewarm('hot') as blocks", database=database)[0]['blocks']
    index_blocks = pg.rows("select pg_prewarm('hot_id', 'buffer') as blocks", database=database)[0]['blocks']
    assert table_blocks >= 1, table_blocks
    assert index_blocks >= 1, index_blocks
    return {'table': table_blocks, 'index': index_blocks}
