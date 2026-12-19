"""file_fdw: query a CSV file on the database server as a table.

Use it for a periodic export or vendor feed when a COPY step is not wanted.
The file stays where it is, and each query reads it again.
The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension, which provides the file_fdw foreign data wrapper.
    pg.create_extension('file_fdw', database=database)

    # Step 2. Write a small CSV file. The server opens the file itself, so the
    # path has to be one the server process can read. The server runs as the
    # user who owns its data directory, so a file placed there is readable.
    path = pg.pgdata / 'recipe_feed.csv'
    path.write_text('id,amount\n1,10.50\n2,4.25\n3,100\n')
    try:
        # Step 3. A server object names a foreign data wrapper. The foreign table
        # then maps the CSV columns to typed columns. The options are:
        #   filename: the absolute path the server reads.
        #   format 'csv': parse the file as CSV.
        #   header 'true': the first line holds column names and is skipped.
        # Setting filename needs superuser or membership in pg_read_server_files.
        pg.psql(f"""
            create server feeds foreign data wrapper file_fdw;
            create foreign table feed (id int, amount numeric) server feeds
                options (filename '{path}', format 'csv', header 'true');
        """, database=database)

        # Step 4. The query reads the file at this moment. count(*) counts the
        # three data rows. numeric keeps the two decimal places, so the sum is
        # 114.75, and the cast to text gives an exact string to compare.
        total = pg.rows("select count(*) as n, sum(amount)::text as total from feed", database=database)[0]
        assert total == {'n': 3, 'total': '114.75'}, total
        return total
    finally:
        # Step 5. Remove the file even if an assertion fails. The foreign table
        # stays in the database until the run ends and the database is dropped.
        path.unlink()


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
