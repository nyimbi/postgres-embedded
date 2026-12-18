"""postgis: spatial types, distances and indexes.

Use it when the application stores coordinates and must answer questions
such as "how far apart" or "what is within 5 km". The geography type works
in metres on the spheroid, so distances are right without choosing a local
projection.
"""


def run(pg, database):
    pg.create_extension('postgis', database=database)
    pg.psql("""
        create table cities (name text primary key, location geography(point, 4326));
        insert into cities values
            ('London', 'SRID=4326;POINT(-0.1276 51.5072)'),
            ('Paris',  'SRID=4326;POINT(2.3522 48.8566)'),
            ('Nairobi', 'SRID=4326;POINT(36.8219 -1.2921)');
        create index cities_location on cities using gist (location);
    """, database=database)

    # London to Paris is about 344 km on the spheroid.
    metres = pg.rows("""
        select st_distance(a.location, b.location) as d
        from cities a, cities b where a.name = 'London' and b.name = 'Paris'
    """, database=database)[0]['d']
    assert 330_000 < metres < 360_000

    near_london = pg.rows("""
        select name from cities
        where st_dwithin(location, st_geogfromtext('SRID=4326;POINT(-0.1 51.5)'), 50000)
    """, database=database)
    assert near_london == [{'name': 'London'}]
    return metres
