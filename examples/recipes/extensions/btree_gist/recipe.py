"""btree_gist: B-tree operator classes for GiST indexes.

An exclusion constraint stops two bookings for the same room from overlapping.
The walkthrough is in README.md.
"""

# PsqlError is the exception the psql wrapper raises when psql exits with an error.
import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database. btree_gist
    # supplies the = operator for int inside a GiST index, which the exclusion
    # constraint below needs next to the range overlap test.
    pg.create_extension('btree_gist', database=database)

    # Step 2. An exclusion constraint: for any two rows, the pair must not satisfy
    # every listed operator at once. "room with =" means the rooms are equal, and
    # "during with &&" means the time ranges overlap. The constraint therefore
    # forbids two overlapping bookings in the same room. tsrange values written
    # as [start, end) include the start and exclude the end, so the 09:00 to 10:00
    # and 10:00 to 11:00 bookings share no instant and both fit. The constraint
    # is backed by a GiST index, which PostgreSQL creates for it.
    pg.psql("""
        create table bookings (
            room int not null,
            during tsrange not null,
            exclude using gist (room with =, during with &&)
        );
        insert into bookings values (101, '[2026-01-10 09:00, 2026-01-10 10:00)');
        insert into bookings values (101, '[2026-01-10 10:00, 2026-01-10 11:00)');
    """, database=database)

    # Step 3. Room 101 at 09:30 to 10:30 overlaps the 09:00 booking. The database
    # must reject it. The test passes only if the insert raises PsqlError and the
    # error names the constraint, which PostgreSQL auto-names as
    # <table>_<columns>_excl. If the insert succeeds, the else branch fails the
    # recipe, so a missing constraint cannot pass silently.
    try:
        pg.psql("insert into bookings values (101, '[2026-01-10 09:30, 2026-01-10 10:30)')",
                database=database)
    except postgres_embedded.PsqlError as error:
        assert 'bookings_room_during_excl' in str(error)
    else:
        raise AssertionError('overlapping booking was accepted')

    # Step 4. The same time in room 102 is allowed. The equality on room is false
    # there, so the exclusion rule does not apply. The final count is 3: two
    # bookings for room 101 and one for room 102.
    pg.psql("insert into bookings values (102, '[2026-01-10 09:30, 2026-01-10 10:30)')",
            database=database)
    count = pg.rows('select count(*) as n from bookings', database=database)[0]['n']
    assert count == 3
    return count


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
