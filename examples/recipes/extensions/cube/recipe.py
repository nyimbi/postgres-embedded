"""cube: multidimensional points and boxes.

Points and boxes in a few dimensions, ordered by Euclidean distance.
The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('cube', database=database)

    # Step 2. Colours as points in RGB space. cube(array[...]) with one array
    # makes a point, a box with zero volume. The GiST index on rgb is there so
    # that nearest-neighbour ordering on rgb can use it.
    pg.psql("""
        create table colours (name text, rgb cube);
        insert into colours values
            ('black', cube(array[0, 0, 0])),
            ('red', cube(array[255, 0, 0])),
            ('dark red', cube(array[139, 0, 0])),
            ('white', cube(array[255, 255, 255]));
        create index colours_rgb on colours using gist (rgb);
    """, database=database)

    # Step 3. Check the distance function on a 3-4-5 triangle. cube_distance
    # returns a double precision value, and round(..., 2) is defined only for
    # numeric, so the value is cast first. The expected result is exactly 5.0.
    assert pg.rows("select round(cube_distance(cube(array[0, 0]), cube(array[3, 4]))::numeric, 2) as d",
                   database=database) == [{'d': 5.0}]

    # Step 4. The two colours nearest to the point (150, 0, 0), a shade between
    # black and red. <-> is the
    # Euclidean distance between cubes, so dark red (139, 0, 0) is 11 away, red
    # (255, 0, 0) is 105 away, and black is 150 away. ORDER BY on <-> with LIMIT 2
    # returns the two closest rows.
    nearest = pg.rows("""
        select name from colours order by rgb <-> cube(array[150, 0, 0]) limit 2
    """, database=database)
    assert [row['name'] for row in nearest] == ['dark red', 'red']

    # Step 5. <@ means "is contained in". The second argument of cube() gives the
    # opposite corner, so the box runs from (200, 200, 200) to (255, 255, 255).
    # Only white lies inside it. Red has zero green, which is below the lower
    # corner's 200, so it falls outside.
    assert pg.rows("select name from colours where rgb <@ cube(array[200, 200, 200], array[255, 255, 255]) "
                   "order by name", database=database) == [{'name': 'white'}]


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
