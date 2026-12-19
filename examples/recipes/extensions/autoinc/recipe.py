"""autoinc: fill an integer column from a sequence on insert.

A trigger takes the next value from a sequence for the id column on each insert.
The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('autoinc', database=database)

    # Step 2. The sequence supplies the numbers, and the table keeps id as a plain
    # int primary key with no default. The trigger runs BEFORE INSERT, so it
    # fills id before the primary key is checked. Its two arguments are the
    # column to fill ('id') and the sequence to draw from ('invoice_seq').
    # The inserts name only note, so the trigger supplies both ids.
    pg.psql("""
        create sequence invoice_seq;
        create table invoices (id int primary key, note text);
        create trigger invoices_autoinc before insert on invoices
            for each row execute function autoinc('id', 'invoice_seq');
        insert into invoices (note) values ('first'), ('second');
    """, database=database)

    # Step 3. Read the rows back in id order. The sequence starts at 1, so the
    # first row gets id 1 and the second gets id 2.
    rows = pg.rows("select id, note from invoices order by id", database=database)
    assert rows == [{'id': 1, 'note': 'first'}, {'id': 2, 'note': 'second'}]
    return rows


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
