"""amcheck: verify that B-tree indexes are structurally sound.

Use it after a crash, a storage fault, or when an index returns wrong rows,
and from a scheduled job on indexes that matter. bt_index_check reads the
index pages and raises an error on the first inconsistency it finds.
"""


def run(pg, database):
    pg.create_extension('amcheck', database=database)
    pg.psql("""
        create table readings (id int, sensor text);
        insert into readings select g, 's' || (g % 50) from generate_series(1, 5000) g;
        create index readings_id_idx on readings (id);
    """, database=database)

    # A void result prints as an empty line; any corruption would raise PsqlError.
    out = pg.psql("select bt_index_check('readings_id_idx'::regclass, true)",
                  database=database, tuples_only=True)
    assert out.strip() == ''
    return out
