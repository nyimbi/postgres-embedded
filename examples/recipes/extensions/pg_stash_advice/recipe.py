"""pg_stash_advice: store planner advice per query and apply it on demand.

A stash is a named store of advice strings keyed by query id. PostgreSQL 19
ships it as contrib. This recipe creates a stash, records advice for two
query ids, reads the stash back, and drops it.
The walkthrough is in README.md.
"""

import postgres_embedded


def run(pg, database):
    # Step 1. Load the extension. Its functions live in the public schema and
    # are named pg_*.
    pg.create_extension('pg_stash_advice', database=database)

    # Step 2. Create a named stash. A stash is empty until advice is added.
    pg.psql("select pg_create_advice_stash('recipe');", database=database)

    # Step 3. Record planner advice for two query ids. The query id is the
    # bigint PostgreSQL computes for a normalised statement (pg_stat_statements
    # exposes it as queryid); any value can be stored, and the advice is only
    # ever applied to a statement whose id matches.
    pg.psql("""
        select pg_set_stashed_advice('recipe', 42, 'Seq Scan on documents');
        select pg_set_stashed_advice('recipe', 43, 'Index Scan using documents_pkey on documents');
    """, database=database)

    # Step 4. List the stashes. The function is set-returning, so rows() gives
    # one dict per stash with the entry count.
    stashes = pg.rows('select * from pg_get_advice_stashes()', database=database)
    assert stashes == [{'stash_name': 'recipe', 'num_entries': 2}], stashes

    # Step 5. Read the contents: one row per query id. The function makes no
    # ordering promise, so sort before asserting.
    entries = sorted(pg.rows("select * from pg_get_advice_stash_contents('recipe')", database=database),
                     key=lambda entry: entry['query_id'])
    assert [entry['query_id'] for entry in entries] == [42, 43], entries
    assert entries[0]['advice_string'] == 'Seq Scan on documents'

    # Step 6. Drop the stash and confirm it is gone.
    pg.psql("select pg_drop_advice_stash('recipe');", database=database)
    assert pg.rows('select * from pg_get_advice_stashes()', database=database) == []
    return entries


if __name__ == '__main__':
    with postgres_embedded.get_server() as pg:
        with pg.new_database(prefix='recipe') as database:
            print(run(pg, database))
