"""tcn: send a NOTIFY whenever a row changes.

Pushes row-level change events to listeners, such as a cache invalidator or a
websocket bridge, instead of polling the table. The walkthrough is in README.md.
"""

import postgres_embedded

import re


def run(pg, database):
    # Step 1. Load the extension into this recipe's own database.
    pg.create_extension('tcn', database=database)

    # Step 2. A table and an after-row trigger for insert, update and delete.
    # triggered_change_notification() is the function that tcn supplies. With no
    # arguments it sends on the channel named tcn.
    pg.psql("""
        create table tickets (id int primary key, status text);
        create trigger tickets_tcn after insert or update or delete on tickets
            for each row execute function triggered_change_notification();
    """, database=database)

    # Step 3. LISTEN subscribes this psql session to the tcn channel. psql prints
    # each notification as text containing 'with payload "..." received', and
    # the regular expression below pulls the payloads out of that text. The
    # trailing select 1 is not needed for the insert's notification to print.
    out = pg.psql("""
        listen tcn;
        insert into tickets values (1, 'open');
        select 1;
    """, database=database)
    payloads = re.findall(r'with payload "(.*)" received', out)

    # Step 4. One insert should produce one payload. The payload quotes the table
    # name, so the check looks for the name as it appears there. The second
    # clause also accepts the bare name.
    assert len(payloads) == 1, out
    assert '"tickets"' in payloads[0] or 'tickets' in payloads[0], payloads[0]
    return payloads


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
