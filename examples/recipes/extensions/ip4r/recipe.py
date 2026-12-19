"""ip4r: IPv4 addresses and ranges with GiST indexing.

Stores CIDR blocks and finds the ones that contain a given address, with a GiST
index behind the lookup. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('ip4r', database=database)

    # Step 2. Three networks stored as ip4r ranges, which take CIDR notation,
    # plus a GiST index on the block column for containment lookups.
    pg.psql("""
        create table networks (owner text, block ip4r);
        insert into networks values
            ('campus', '10.0.0.0/8'),
            ('office', '192.168.10.0/24'),
            ('vpn', '172.16.0.0/12');
        create index networks_block on networks using gist (block);
    """, database=database)

    # Step 3. "Which block contains 10.20.30.40?"  >>= reads "contains or equals",
    # with the block on the left. The address is cast to ip4 so that the
    # operator sees a single address. Only the campus block (10.0.0.0/8) holds it.
    owners = pg.rows("select owner from networks where block >>= '10.20.30.40'::ip4 order by owner",
                     database=database)
    assert owners == [{'owner': 'campus'}]
    # Step 4. The same question for an address inside the office /24. Only the
    # office block matches.
    assert pg.rows("select owner from networks where block >>= '192.168.10.7'::ip4",
                   database=database) == [{'owner': 'office'}]
    # Step 5. A public address that no block covers. The query returns no rows,
    # which shows that a miss is an empty result and not a false match.
    assert pg.rows("select owner from networks where block >>= '8.8.8.8'::ip4",
                   database=database) == []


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
