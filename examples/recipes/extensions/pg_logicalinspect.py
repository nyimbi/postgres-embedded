"""pg_logicalinspect: inspect the snapshot files behind logical decoding.

Use it when a logical replication slot stalls and you need the snapshot state
the decoder rebuilt from disk. The snapshot files exist only when wal_level is
logical, which is not the default (replica). This recipe asserts the functions
are installed. It reads a real snapshot file only when the server was started
with get_server(config={'wal_level': 'logical'}); the shared test server keeps
the default, so the recipe returns after the function check there.
"""


def run(pg, database):
    pg.create_extension('pg_logicalinspect', database=database)
    functions = [row['proname'] for row in pg.rows(
        "select proname from pg_proc where proname like 'pg_get_logical_snapshot%' order by proname",
        database=database)]
    assert functions == ['pg_get_logical_snapshot_info', 'pg_get_logical_snapshot_meta'], functions

    if pg.psql('show wal_level;', database=database, tuples_only=True).strip() != 'logical':
        return functions

    # A new slot writes a snapshot file under pg_logical/snapshots.
    slot = 'recipe_logicalinspect'
    pg.psql(f"select pg_create_logical_replication_slot('{slot}', 'test_decoding')", database=database)
    try:
        snapshots = sorted((pg.pgdata / 'pg_logical' / 'snapshots').glob('*.snap'))
        assert snapshots, 'a new logical slot should write a snapshot file'
        meta = pg.rows("select version from pg_get_logical_snapshot_meta(:'file')",
                       variables={'file': f'pg_logical/snapshots/{snapshots[-1].name}'},
                       database=database)
        assert meta[0]['version'] >= 1, meta
        return meta
    finally:
        pg.psql(f"select pg_drop_replication_slot('{slot}')", database=database)
