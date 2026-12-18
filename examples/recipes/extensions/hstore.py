"""hstore: key/value pairs stored in a single column.

Use it for sparse attributes that vary per row (product options, import
metadata) when a full table per attribute set is overkill. A GIN index serves
key-existence and containment queries.
"""


def run(pg, database):
    pg.create_extension('hstore', database=database)
    pg.psql("""
        create table products (sku text primary key, attrs hstore);
        insert into products values
            ('tee-1', '"colour"=>"red", "size"=>"M"'),
            ('tee-2', '"colour"=>"blue"'),
            ('mug-1', '"capacity"=>"350ml"');
        create index products_attrs on products using gin (attrs);
    """, database=database)

    assert pg.rows("select attrs -> 'size' as size from products where sku = 'tee-1'",
                   database=database) == [{'size': 'M'}]
    with_colour = pg.rows("select sku from products where attrs ? 'colour' order by sku",
                          database=database)
    assert with_colour == [{'sku': 'tee-1'}, {'sku': 'tee-2'}]
    assert pg.rows("select sku from products where attrs @> '\"colour\"=>\"red\"'::hstore",
                   database=database) == [{'sku': 'tee-1'}]
