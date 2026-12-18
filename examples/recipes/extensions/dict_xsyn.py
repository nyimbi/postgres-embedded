"""dict_xsyn: text search dictionary for synonyms.

Use it so that a search for one word also finds documents that use its
abbreviations or alternative names, driven by a plain rules file that you can
edit without touching the schema.
"""


def run(pg, database):
    pg.create_extension('dict_xsyn', database=database)
    pg.psql("""
        create text search dictionary xsyn_dict (template = xsyn_template, rules = 'xsyn_sample');
        create text search configuration syn (copy = simple);
        alter text search configuration syn
            alter mapping for asciiword with xsyn_dict, simple;
        create table papers (id int, body text);
        insert into papers values
            (1, 'Observations of a supernova in the Large Magellanic Cloud'),
            (2, 'Spectra of galaxies at high redshift');
    """, database=database)

    # The sample rules file says "supernova sn sne 1987a": indexing the word
    # also indexes its synonyms, so a query for any of them finds the document.
    expanded = pg.rows("select ts_lexize('xsyn_dict', 'supernova') as v", database=database)
    assert set(expanded[0]['v']) == {'supernova', 'sn', 'sne', '1987a'}
    found = pg.rows("""
        select id from papers
        where to_tsvector('syn', body) @@ to_tsquery('syn', 'sne')
    """, database=database)
    assert found == [{'id': 1}]
