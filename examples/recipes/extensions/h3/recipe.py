"""h3: Uber's hexagonal hierarchical spatial index.

Buckets points into hexagonal cells at a chosen resolution, for grouping,
heatmaps and "within k rings" queries. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension, which provides the h3index type and the h3_* functions.
    pg.create_extension('h3', database=database)

    # Step 2. Two pickups as point values. A point is written point(x, y), and
    # h3 reads x as longitude and y as latitude, so Nairobi is point(36.82, -1.29).
    # The cell column starts empty. The update then converts each point to an
    # H3 cell at resolution 9, which is about 0.1 square kilometre per hexagon.
    pg.psql("""
        create table pickups (id int primary key, location point, cell h3index);
        insert into pickups values
            (1, point(36.8219, -1.2921), null),
            (2, point(36.8230, -1.2905), null);
        update pickups set cell = h3_lat_lng_to_cell(location, 9);
    """, database=database)

    # Step 3. The two pickups are a few hundred metres apart. At resolution 9
    # they can land in one cell or in neighbouring cells, and either way they sit
    # within one ring of each other. The first pickup's cell is the centre for
    # the next two checks. cell::text turns the h3index value into a string that
    # the next f-strings can put into SQL.
    cells = pg.rows("select id, cell::text as cell from pickups order by id", database=database)
    assert len(cells) == 2
    centre = cells[0]['cell']

    # Step 4. h3_get_resolution reads the resolution back from the cell. The
    # '...'::h3index cast turns the text literal into the h3index type.
    resolution = pg.rows(f"select h3_get_resolution('{centre}'::h3index) as r",
                         database=database)[0]['r']
    assert resolution == 9

    # Step 5. h3_grid_disk(cell, k) returns every cell within k steps of the
    # centre, including the centre itself. For k = 1 that is the cell plus its
    # six neighbours, so the count is 7. count(*) counts the returned rows.
    ring = pg.rows(f"select count(*) as n from h3_grid_disk('{centre}'::h3index, 1)",
                   database=database)[0]['n']
    assert ring == 7
    return centre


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
