"""file_fdw: query a CSV file on the database server as a table.

Use it for a periodic export, such as a bank statement or a vendor feed, when
a COPY step is not wanted: the file stays where it is and every query reads it
fresh. The path must be absolute and readable by the server process. Creating
the foreign table needs superuser or the pg_read_server_files role.
"""


def run(pg, database):
    pg.create_extension('file_fdw', database=database)
    # The server runs as the user who owns its data directory, so a file there is readable.
    path = pg.pgdata / 'recipe_feed.csv'
    path.write_text('id,amount\n1,10.50\n2,4.25\n3,100\n')
    try:
        pg.psql(f"""
            create server feeds foreign data wrapper file_fdw;
            create foreign table feed (id int, amount numeric) server feeds
                options (filename '{path}', format 'csv', header 'true');
        """, database=database)
        total = pg.rows("select count(*) as n, sum(amount)::text as total from feed", database=database)[0]
        assert total == {'n': 3, 'total': '114.75'}, total
        return total
    finally:
        path.unlink()
