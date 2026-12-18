"""tcn: send a NOTIFY whenever a row changes.

Use it to push row-level change events to listeners, such as a cache
invalidator or a websocket bridge, instead of polling the table. The payload
is JSON naming the table and the operation, so a listener can react to the
rows it cares about.
"""

import re


def run(pg, database):
    pg.create_extension('tcn', database=database)
    pg.psql("""
        create table tickets (id int primary key, status text);
        create trigger tickets_tcn after insert or update or delete on tickets
            for each row execute function triggered_change_notification();
    """, database=database)

    # psql prints each notification after the command that follows it.
    out = pg.psql("""
        listen tcn;
        insert into tickets values (1, 'open');
        select 1;
    """, database=database)
    payloads = re.findall(r'with payload "(.*)" received', out)
    assert len(payloads) == 1, out
    assert '"tickets"' in payloads[0] or 'tickets' in payloads[0], payloads[0]
    return payloads
