"""hstore: key/value pairs stored in a single column.

Holds sparse attributes that vary per row, such as product options, without a
table per attribute set. A GIN index serves key and containment queries.
The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension, which provides the hstore type and its operators.
    pg.create_extension('hstore', database=database)

    # Step 2. Each row carries its own set of keys. An hstore value is written as
    # "key"=>"value" pairs separated by commas, and "=>" joins a key to its value.
    # The GIN index stores each key and key-value pair as index entries, so the
    # ? and @> operators can use it.
    pg.psql("""
        create table products (sku text primary key, attrs hstore);
        insert into products values
            ('tee-1', '"colour"=>"red", "size"=>"M"'),
            ('tee-2', '"colour"=>"blue"'),
            ('mug-1', '"capacity"=>"350ml"');
        create index products_attrs on products using gin (attrs);
    """, database=database)

    # Step 3. attrs -> 'size' returns the value for the key size as text, or NULL
    # when the key is absent. Only tee-1 has a size.
    assert pg.rows("select attrs -> 'size' as size from products where sku = 'tee-1'",
                   database=database) == [{'size': 'M'}]

    # Step 4. attrs ? 'colour' is true when the hstore has the key colour, whatever
    # its value. Both tees have a colour, and the mug does not.
    with_colour = pg.rows("select sku from products where attrs ? 'colour' order by sku",
                          database=database)
    assert with_colour == [{'sku': 'tee-1'}, {'sku': 'tee-2'}]

    # Step 5. @> reads "contains". The left side must hold every key and value
    # on the right. The right side is cast to hstore so the operator resolves.
    # The double quotes inside the SQL string are hstore syntax. The backslashes
    # in the Python source only escape those quotes for Python.
    assert pg.rows("select sku from products where attrs @> '\"colour\"=>\"red\"'::hstore",
                   database=database) == [{'sku': 'tee-1'}]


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
