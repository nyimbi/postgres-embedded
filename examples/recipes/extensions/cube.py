"""cube: multidimensional points and boxes.

Use it for vector-like data with a few dimensions, such as colours or feature
scores, when you need Euclidean distance (<->) with a GiST index for
nearest-neighbour ordering.
"""


def run(pg, database):
    pg.create_extension('cube', database=database)
    pg.psql("""
        create table colours (name text, rgb cube);
        insert into colours values
            ('black', cube(array[0, 0, 0])),
            ('red', cube(array[255, 0, 0])),
            ('dark red', cube(array[139, 0, 0])),
            ('white', cube(array[255, 255, 255]));
        create index colours_rgb on colours using gist (rgb);
    """, database=database)

    assert pg.rows("select round(cube_distance(cube(array[0, 0]), cube(array[3, 4]))::numeric, 2) as d",
                   database=database) == [{'d': 5.0}]
    nearest = pg.rows("""
        select name from colours order by rgb <-> cube(array[150, 0, 0]) limit 2
    """, database=database)
    assert [row['name'] for row in nearest] == ['dark red', 'red']
    assert pg.rows("select name from colours where rgb <@ cube(array[200, 200, 200], array[255, 255, 255]) "
                   "order by name", database=database) == [{'name': 'white'}]
