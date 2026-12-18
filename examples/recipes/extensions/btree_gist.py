"""btree_gist: B-tree operator classes for GiST indexes.

Use it to put an exclusion constraint on a scheduling column next to an
equality column, such as no two bookings for the same room at the same
time. The constraint lives in the database, so no application code can
race past it.
"""

import postgres_embedded


def run(pg, database):
    pg.create_extension('btree_gist', database=database)
    pg.psql("""
        create table bookings (
            room int not null,
            during tsrange not null,
            exclude using gist (room with =, during with &&)
        );
        insert into bookings values (101, '[2026-01-10 09:00, 2026-01-10 10:00)');
        insert into bookings values (101, '[2026-01-10 10:00, 2026-01-10 11:00)');
    """, database=database)

    # Same room, overlapping hour: the constraint rejects it.
    try:
        pg.psql("insert into bookings values (101, '[2026-01-10 09:30, 2026-01-10 10:30)')",
                database=database)
    except postgres_embedded.PsqlError as error:
        assert 'bookings_room_during_excl' in str(error)
    else:
        raise AssertionError('overlapping booking was accepted')

    # Another room at the same time is fine.
    pg.psql("insert into bookings values (102, '[2026-01-10 09:30, 2026-01-10 10:30)')",
            database=database)
    count = pg.rows('select count(*) as n from bookings', database=database)[0]['n']
    assert count == 3
    return count
