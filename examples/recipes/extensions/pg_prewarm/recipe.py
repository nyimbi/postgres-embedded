"""pg_prewarm: load a relation's pages into the buffer cache.

It reads a table and an index into shared buffers and reports how many blocks it
read. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('pg_prewarm', database=database)

    # Step 2. A table of 10000 rows, each with a 200 byte body so the table spans
    # many 8 kB pages, plus a B-tree index on id for pg_prewarm to load.
    pg.psql("""
        create table hot (id int, body text);
        insert into hot select g, repeat('x', 200) from generate_series(1, 10000) g;
        create index hot_id on hot (id);
    """, database=database)

    # Step 3. Warm the table. With one argument pg_prewarm uses its default mode,
    # 'buffer', which reads the blocks into shared buffers. It returns the number
    # of blocks it read.
    table_blocks = pg.rows("select pg_prewarm('hot') as blocks", database=database)[0]['blocks']

    # Step 4. Warm the index. The mode is passed explicitly here. 'buffer' is also
    # the default, so the argument only makes the intent visible to a reader.
    index_blocks = pg.rows("select pg_prewarm('hot_id', 'buffer') as blocks", database=database)[0]['blocks']

    # Step 5. Each call must report at least one block. The recipe checks the
    # counts only, not that later queries got faster.
    assert table_blocks >= 1, table_blocks
    assert index_blocks >= 1, index_blocks
    return {'table': table_blocks, 'index': index_blocks}


if __name__ == '__main__':
    import platform

    _skip = (globals().get('SKIP_ON') or {}).get(platform.system())
    if _skip:
        print(f'skipped: {_skip}')
    else:
        with postgres_embedded.get_server(preload=globals().get('PRELOAD'),
                                          config=globals().get('CONFIG')) as pg:
            with pg.new_database(prefix='recipe') as database:
                run(pg, database)
                print('recipe ok')
