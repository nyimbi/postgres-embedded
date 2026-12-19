"""postgis: spatial types, distances and indexes.

Stores coordinates as geography values and answers distance and proximity
questions in metres. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load PostGIS into the recipe's database.
    pg.create_extension('postgis', database=database)

    # Step 2. Three cities stored as geography(point, 4326). 4326 is the SRID
    # (spatial reference identifier) for WGS 84, the latitude and longitude system
    # used by GPS. A geography column does its maths on the surface of the Earth
    # (the spheroid), so results come out in metres without a local projection.
    #
    # Each value is EWKT text: SRID=4326; then POINT(longitude latitude). Longitude
    # comes first, so London is -0.1276 east and 51.5072 north.
    #
    # The GiST index on location lets the proximity query in step 4 use an index
    # instead of checking every row.
    pg.psql("""
        create table cities (name text primary key, location geography(point, 4326));
        insert into cities values
            ('London', 'SRID=4326;POINT(-0.1276 51.5072)'),
            ('Paris',  'SRID=4326;POINT(2.3522 48.8566)'),
            ('Nairobi', 'SRID=4326;POINT(36.8219 -1.2921)');
        create index cities_location on cities using gist (location);
    """, database=database)

    # Step 3. st_distance returns the distance in metres along the spheroid. The
    # self-join pairs the London row with the Paris row, so the query returns one
    # value. London to Paris is about 344 km, roughly 343,900 m. The assertion
    # allows a range of 330 km to 360 km, so it does not depend on the exact
    # spheroid formula.
    metres = pg.rows("""
        select st_distance(a.location, b.location) as d
        from cities a, cities b where a.name = 'London' and b.name = 'Paris'
    """, database=database)[0]['d']
    assert 330_000 < metres < 360_000

    # Step 4. st_geogfromtext turns the EWKT string into a geography value, the
    # type the location column holds. st_dwithin(a, b, metres) is true when the
    # two points are within that distance. The point used here is in central
    # London, so only London is within 50 km. st_dwithin is the form of the check
    # that can use the GiST index.
    near_london = pg.rows("""
        select name from cities
        where st_dwithin(location, st_geogfromtext('SRID=4326;POINT(-0.1 51.5)'), 50000)
    """, database=database)

    # Only London should come back.
    assert near_london == [{'name': 'London'}]
    return metres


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
