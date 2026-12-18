"""autoinc: fill an integer column from a sequence on insert.

Use it on tables that need a sequence-backed key but must keep the column a
plain integer, for example when an older schema or import tool expects that
layout. For new tables, a serial or identity column is the simpler choice.
"""


def run(pg, database):
    pg.create_extension('autoinc', database=database)
    pg.psql("""
        create sequence invoice_seq;
        create table invoices (id int primary key, note text);
        create trigger invoices_autoinc before insert on invoices
            for each row execute function autoinc('id', 'invoice_seq');
        insert into invoices (note) values ('first'), ('second');
    """, database=database)

    rows = pg.rows("select id, note from invoices order by id", database=database)
    assert rows == [{'id': 1, 'note': 'first'}, {'id': 2, 'note': 'second'}]
    return rows
