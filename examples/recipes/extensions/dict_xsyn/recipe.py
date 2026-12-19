"""dict_xsyn: text search dictionary for synonyms.

Makes a search for one word also match documents that use its abbreviations
or alternative names. The synonyms come from a plain rules file.
The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension, which provides the xsyn_template template.
    pg.create_extension('dict_xsyn', database=database)

    # Step 2. A dictionary is a named instance of a template. Here xsyn_dict uses
    # the xsyn_template template and reads the synonym list from the file
    # xsyn_sample.rules, which ships in the server's tsearch_data directory.
    # A configuration is an ordered set of dictionaries. "copy = simple" starts
    # from a copy of the built-in simple configuration. The mapping then sends
    # asciiword tokens (plain ASCII words) to xsyn_dict first and simple second.
    # The first dictionary that recognises a word wins, so words missing from
    # the rules file fall through to simple. The table holds two short documents.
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

    # Step 3. The sample rules file has the line "supernova sn sne 1987a".
    # ts_lexize returns the word and its synonyms as one array. The recipe
    # compares them as a set, so the order of the array does not matter.
    expanded = pg.rows("select ts_lexize('xsyn_dict', 'supernova') as v", database=database)
    assert set(expanded[0]['v']) == {'supernova', 'sn', 'sne', '1987a'}

    # Step 4. to_tsvector builds the searchable form of each body and to_tsquery
    # builds the query. Both use the syn configuration, so the query word sne
    # goes through the same dictionaries as the stored text. @@ is the match
    # operator. Only document 1 mentions supernova, so only it matches.
    found = pg.rows("""
        select id from papers
        where to_tsvector('syn', body) @@ to_tsquery('syn', 'sne')
    """, database=database)
    assert found == [{'id': 1}]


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
