"""ip4r: IPv4 addresses and ranges with GiST indexing.

Use it for IP allow-lists, geo-IP blocks and network ownership tables, where a
row holds a CIDR block and you ask which blocks contain a given address.
"""


def run(pg, database):
    pg.create_extension('ip4r', database=database)
    pg.psql("""
        create table networks (owner text, block ip4r);
        insert into networks values
            ('campus', '10.0.0.0/8'),
            ('office', '192.168.10.0/24'),
            ('vpn', '172.16.0.0/12');
        create index networks_block on networks using gist (block);
    """, database=database)

    owners = pg.rows("select owner from networks where block >>= '10.20.30.40'::ip4 order by owner",
                     database=database)
    assert owners == [{'owner': 'campus'}]
    assert pg.rows("select owner from networks where block >>= '192.168.10.7'::ip4",
                   database=database) == [{'owner': 'office'}]
    assert pg.rows("select owner from networks where block >>= '8.8.8.8'::ip4",
                   database=database) == []
