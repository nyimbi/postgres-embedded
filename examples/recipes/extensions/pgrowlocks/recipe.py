"""pgrowlocks: see which rows are locked and by which backends.

Lists the locked rows of a table, the lock mode on each, and the backends that
hold them. The walkthrough is in README.md.
"""

import postgres_embedded

import subprocess
import time

from postgres_embedded._commands import executable


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('pgrowlocks', database=database)

    # Step 2. Three accounts for the lock to act on.
    pg.psql("""
        create table accounts (id int primary key, balance int);
        insert into accounts values (1, 100), (2, 200), (3, 300);
    """, database=database)

    # Step 3. Start a second session, the lock holder. It is a separate psql
    # process, so its transaction is not the one the recipe reads from. -X skips
    # the user's psqlrc file, and -q hides psql's chatter. pg.get_uri gives the
    # connection string for the recipe's database.
    holder = subprocess.Popen(
        [str(executable('psql')), '-X', '-q', '-d', pg.get_uri(database=database)],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        # The script goes in through stdin. communicate() would wait for psql to
        # exit, which only happens after the lock is released, so the script is
        # written and the pipe closed by hand. Closing stdin tells psql the script
        # has ended, so it runs it.
        #
        # The script takes a row lock on account 2 with FOR UPDATE, holds it for
        # three seconds with pg_sleep, then commits and releases it.
        stdin = holder.stdin
        assert stdin is not None
        stdin.write("""
            begin;
            select * from accounts where id = 2 for update;
            select pg_sleep(3);
            commit;
        """)
        stdin.close()
        holder.stdin = None   # so communicate() does not try to close it again

        # Step 4. Poll pgrowlocks until the holder's lock is visible. The holder
        # runs in parallel, so the lock may not exist yet on the first call. The
        # loop stops at the first non-empty result or after 30 seconds.
        #
        # pgrowlocks('accounts') scans the table and returns one row for each
        # locked row. locked_row is the row's tuple ID, modes lists the lock modes
        # on it, and pids lists the process IDs of the backends holding it.
        locked = []
        deadline = time.monotonic() + 30
        while not locked and time.monotonic() < deadline:
            locked = pg.rows("select locked_row, modes, pids from pgrowlocks('accounts')",
                             database=database)
            time.sleep(0.1)

        # The holder locked only account 2, so exactly one row should appear. FOR
        # UPDATE takes the 'For Update' lock mode. One backend holds the lock.
        assert len(locked) == 1, locked
        assert locked[0]['modes'] == ['For Update']
        assert len(locked[0]['pids']) == 1

        # Step 5. Wait for the holder to commit, then check that psql exited
        # cleanly. A non-zero exit code means the script failed, and stderr says why.
        _, errors = holder.communicate(timeout=60)
        assert holder.returncode == 0, errors
    finally:
        # If an assertion failed above, the holder may still be running. Kill it so
        # the lock is released and the server can shut down.
        if holder.poll() is None:
            holder.kill()
            holder.wait()
    return locked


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
