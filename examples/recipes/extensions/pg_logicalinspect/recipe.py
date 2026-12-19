"""pg_logicalinspect: inspect the snapshot files behind logical decoding.

It reads the snapshot state that a logical replication slot rebuilt from disk.
The walkthrough is in README.md.
"""

import postgres_embedded


CONFIG = {'wal_level': 'logical'}


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database. The functions
    # it adds only read files that the server already wrote.
    pg.create_extension('pg_logicalinspect', database=database)

    # Step 2. Check that both snapshot functions are installed. The query matches
    # by name prefix, so a missing function shows up as a failed assertion.
    functions = [row['proname'] for row in pg.rows(
        "select proname from pg_proc where proname like 'pg_get_logical_snapshot%' order by proname",
        database=database)]
    assert functions == ['pg_get_logical_snapshot_info', 'pg_get_logical_snapshot_meta'], functions

    # Step 3. Snapshot files are written only when wal_level is logical, so the
    # recipe asks the test harness for such a server through CONFIG.
    assert pg.psql('show wal_level;', database=database, tuples_only=True).strip() == 'logical'

    # Step 4. Create a logical slot with the test_decoding plugin, make a change,
    # and decode it. Decoding is what makes the slot save a snapshot file under
    # pg_logical/snapshots; creating the slot alone does not.
    slot = 'recipe_logicalinspect'
    pg.psql(f"select pg_create_logical_replication_slot('{slot}', 'test_decoding')", database=database)
    try:
        decode = f"select count(*) from pg_logical_slot_get_changes('{slot}', null, null)"
        pg.psql("create table decoded (a int); insert into decoded values (1);", database=database)
        pg.psql("checkpoint", database=database)
        pg.psql(decode, database=database)
        pg.psql("insert into decoded values (2)", database=database)
        pg.psql(decode, database=database)
        snapshots = sorted((pg.pgdata / 'pg_logical' / 'snapshots').glob('*.snap'))
        assert snapshots, 'a new logical slot should write a snapshot file'

        # Step 5. Read the header of the newest file. The function wants the bare
        # file name (not a path), passed as the psql variable :'file'.
        # The function returns the snapshot's version field.
        meta = pg.rows("select version from pg_get_logical_snapshot_meta(:'file')",
                       variables={'file': snapshots[-1].name},
                       database=database)
        assert meta[0]['version'] >= 1, meta
        return meta
    finally:
        # Step 6. Drop the slot even when an assertion failed. A slot that is left
        # behind keeps WAL on disk, because it still needs that WAL to decode.
        pg.psql(f"select pg_drop_replication_slot('{slot}')", database=database)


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
