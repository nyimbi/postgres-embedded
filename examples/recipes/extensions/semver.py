"""semver: semantic version numbers with correct ordering.

Use it for package, release and migration versions, so that ORDER BY and
comparisons follow the semver precedence rules (1.10.0 is newer than 1.9.0)
instead of text order.
"""


def run(pg, database):
    pg.create_extension('semver', database=database)
    pg.psql("""
        create table releases (version semver);
        insert into releases values ('1.10.0'), ('1.9.0'), ('1.9.0-rc.1'), ('2.0.0');
    """, database=database)

    ordered = pg.rows("select version::text as v from releases order by version", database=database)
    assert [row['v'] for row in ordered] == ['1.9.0-rc.1', '1.9.0', '1.10.0', '2.0.0']
    assert pg.rows("select '1.2.3'::semver < '1.10.0'::semver as lt", database=database) == [
        {'lt': True}]
    assert pg.rows("select version::text as v from releases where version >= '1.9.0'::semver "
                   "order by version limit 1", database=database) == [{'v': '1.9.0'}]
