"""pgrowlocks: see which rows are locked and by which backends.

Use it when a query is stuck behind a row lock and you need to know which
rows are locked, in what mode, and by which process. It scans the heap, so
it is a diagnostic to run on demand, not something to poll on a large table.
"""

import subprocess
import time

from postgres_embedded._commands import executable


def run(pg, database):
    pg.create_extension('pgrowlocks', database=database)
    pg.psql("""
        create table accounts (id int primary key, balance int);
        insert into accounts values (1, 100), (2, 200), (3, 300);
    """, database=database)

    # A second session takes a row lock and holds it for a few seconds.
    holder = subprocess.Popen(
        [str(executable('psql')), '-X', '-q', '-d', pg.get_uri(database=database)],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        # Feed the script through a thread-free path: communicate() would block
        # until the lock is released, so write and close the pipe by hand.
        stdin = holder.stdin
        assert stdin is not None
        stdin.write("""
            begin;
            select * from accounts where id = 2 for update;
            select pg_sleep(3);
            commit;
        """)
        stdin.close()

        locked = []
        deadline = time.monotonic() + 30
        while not locked and time.monotonic() < deadline:
            locked = pg.rows("select locked_row, modes, pids from pgrowlocks('accounts')",
                             database=database)
            time.sleep(0.1)

        assert len(locked) == 1, locked
        assert locked[0]['modes'] == ['For Update']
        assert len(locked[0]['pids']) == 1
        _, errors = holder.communicate(timeout=60)
        assert holder.returncode == 0, errors
    finally:
        if holder.poll() is None:
            holder.kill()
            holder.wait()
    return locked
