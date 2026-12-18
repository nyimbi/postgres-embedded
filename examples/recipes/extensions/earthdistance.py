"""earthdistance: great-circle distance between points on Earth.

Use it for "stores within 10 km" or "nearest branch" queries on latitude and
longitude. It returns metres and can use a GiST index through earth_box().
Depends on cube, so it is installed with cascade.
"""


def run(pg, database):
    pg.create_extension('earthdistance', database=database, cascade=True)
    pg.psql("""
        create table branches (name text, location earth);
        insert into branches values
            ('London', ll_to_earth(51.5074, -0.1278)),
            ('Paris', ll_to_earth(48.8566, 2.3522)),
            ('Nairobi', ll_to_earth(-1.2921, 36.8219));
        create index branches_location on branches using gist (location);
    """, database=database)

    metres = pg.rows("""
        select round(earth_distance(ll_to_earth(51.5074, -0.1278), ll_to_earth(48.8566, 2.3522))) as m
    """, database=database)[0]['m']
    assert 340000 <= metres <= 346000

    near_london = pg.rows("""
        select name from branches
        where earth_box(ll_to_earth(51.5, -0.12), 100000) @> location
          and earth_distance(location, ll_to_earth(51.5, -0.12)) < 100000
    """, database=database)
    assert near_london == [{'name': 'London'}]
