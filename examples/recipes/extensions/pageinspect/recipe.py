"""pageinspect: look inside table and index pages.

Decodes the raw 8 kB pages of a table to show its page header and line pointers.
It is a storage debugging tool. The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('pageinspect', database=database)

    # Step 2. A three-row table. With rows this small, all of them land on
    # block 0, the first page of the table.
    pg.psql("""
        create table notes (id int, body text);
        insert into notes values (1, 'alpha'), (2, 'beta'), (3, 'gamma');
    """, database=database)

    # Step 3. get_raw_page('notes', 0) returns page 0 as bytes, and page_header
    # decodes the page header. pagesize is the block size, 8192 bytes by default.
    # lower and upper are byte offsets into the page.
    header = pg.rows("select pagesize, lower, upper from page_header(get_raw_page('notes', 0))",
                     database=database)
    assert header[0]['pagesize'] == 8192
    # Line pointers grow up from 'lower', tuple data grows down from 'upper'.
    # The gap between them is free space, so lower must be below upper.
    assert header[0]['lower'] < header[0]['upper']

    # Step 4. heap_page_items lists one entry per line pointer on the page, with
    # its number (lp) and state flags (lp_flags). Each inserted row gets its own
    # pointer, so the numbers are 1, 2 and 3. The recipe does not check lp_flags.
    items = pg.rows("""
        select lp, lp_flags from heap_page_items(get_raw_page('notes', 0)) order by lp
    """, database=database)
    assert [item['lp'] for item in items] == [1, 2, 3]
    return items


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
