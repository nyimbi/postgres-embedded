"""h3: Uber's hexagonal hierarchical spatial index.

Use it to bucket points into hexagonal cells at a chosen resolution, for
grouping, heatmaps or "everything within k rings of here" queries. Cells are
plain integers, so they index and join like any other key.
"""


def run(pg, database):
    pg.create_extension('h3', database=database)
    pg.psql("""
        create table pickups (id int primary key, location point, cell h3index);
        insert into pickups values
            (1, point(36.8219, -1.2921), null),
            (2, point(36.8230, -1.2905), null);
        update pickups set cell = h3_lat_lng_to_cell(location, 9);
    """, database=database)

    # Two pickups a few hundred metres apart can share a resolution-9 cell
    # or sit in neighbouring cells; either way they are within one ring.
    cells = pg.rows("select id, cell::text as cell from pickups order by id", database=database)
    assert len(cells) == 2
    centre = cells[0]['cell']

    resolution = pg.rows(f"select h3_get_resolution('{centre}'::h3index) as r",
                         database=database)[0]['r']
    assert resolution == 9

    # A disk of radius 1 is the cell itself plus its six neighbours.
    ring = pg.rows(f"select count(*) as n from h3_grid_disk('{centre}'::h3index, 1)",
                   database=database)[0]['n']
    assert ring == 7
    return centre
