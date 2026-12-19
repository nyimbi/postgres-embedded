"""earthdistance: great-circle distance between points on Earth.

Answers "stores within 10 km" and "nearest branch" questions on latitude and
longitude. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. earthdistance is built on the cube extension. cascade = True tells
    # CREATE EXTENSION to install cube first, so this one call sets up both.
    pg.create_extension('earthdistance', database=database, cascade=True)

    # Step 2. The location column has type earth, a point on the Earth's surface
    # stored as a cube. ll_to_earth(latitude, longitude) converts degrees to that
    # form, so the latitude comes first. The GiST index on earth uses the cube
    # index support, which is what the box test in step 4 relies on.
    pg.psql("""
        create table branches (name text, location earth);
        insert into branches values
            ('London', ll_to_earth(51.5074, -0.1278)),
            ('Paris', ll_to_earth(48.8566, 2.3522)),
            ('Nairobi', ll_to_earth(-1.2921, 36.8219));
        create index branches_location on branches using gist (location);
    """, database=database)

    # Step 3. earth_distance returns the distance in metres along the great circle.
    # round(...) drops the fraction, and the range check allows for the spherical
    # model: London to Paris is about 344 km.
    metres = pg.rows("""
        select round(earth_distance(ll_to_earth(51.5074, -0.1278), ll_to_earth(48.8566, 2.3522))) as m
    """, database=database)[0]['m']
    assert 340000 <= metres <= 346000

    # Step 4. Find the branches within 100 km of a point near London. The query
    # has two conditions. earth_box(point, radius) returns a cube box that
    # surrounds the circle, and @> ("contains") checks whether the location falls
    # in that box. The GiST index serves this check. The box covers more area
    # than the circle, so the second condition, earth_distance < 100000, checks
    # the exact distance in metres.
    near_london = pg.rows("""
        select name from branches
        where earth_box(ll_to_earth(51.5, -0.12), 100000) @> location
          and earth_distance(location, ll_to_earth(51.5, -0.12)) < 100000
    """, database=database)
    assert near_london == [{'name': 'London'}]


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
