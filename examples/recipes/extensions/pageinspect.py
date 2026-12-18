"""pageinspect: look inside table and index pages.

Use it to see how PostgreSQL lays data out on disk: page headers, line
pointers, tuple headers and free space. It is a debugging tool for storage
questions, not for application queries. It reads raw pages, so it needs a
superuser or an explicit grant.
"""


def run(pg, database):
    pg.create_extension('pageinspect', database=database)
    pg.psql("""
        create table notes (id int, body text);
        insert into notes values (1, 'alpha'), (2, 'beta'), (3, 'gamma');
    """, database=database)

    header = pg.rows("select pagesize, lower, upper from page_header(get_raw_page('notes', 0))",
                     database=database)
    assert header[0]['pagesize'] == 8192
    # Line pointers grow up from 'lower', tuple data grows down from 'upper'.
    assert header[0]['lower'] < header[0]['upper']

    items = pg.rows("""
        select lp, lp_flags from heap_page_items(get_raw_page('notes', 0)) order by lp
    """, database=database)
    assert [item['lp'] for item in items] == [1, 2, 3]
    return items
