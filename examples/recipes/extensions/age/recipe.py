"""age: Apache AGE graph database queries (openCypher inside PostgreSQL).

Builds a small graph of people and walks it two hops with openCypher.
The walkthrough is in README.md.
"""

# Each psql call is a new session, so every statement that touches the graph
# starts with this preamble. LOAD 'age' loads the AGE library into the session,
# and search_path puts ag_catalog first so that cypher() and create_graph()
# resolve without a schema prefix.
SESSION = """
    LOAD 'age';
    SET search_path = ag_catalog, "$user", public;
"""


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('age', database=database)

    # Step 2. Create a graph called social, then add three Person nodes and two
    # KNOWS edges: Ada knows Grace, and Grace knows Linus. cypher() takes the
    # graph name and a dollar-quoted ($$ ... $$) openCypher string, so the
    # quotes inside the query need no escaping. The CREATE returns no rows,
    # and "as (v agtype)" declares the output column that cypher() needs.
    pg.psql(SESSION + """
        select create_graph('social');
        select * from cypher('social', $$
            CREATE (:Person {name: 'Ada'})-[:KNOWS]->(:Person {name: 'Grace'})
                   -[:KNOWS]->(:Person {name: 'Linus'})
        $$) as (v agtype);
    """, database=database)

    # Step 3. Friends of friends of Ada. The pattern [:KNOWS*2] matches paths of
    # exactly two KNOWS edges, so Grace (one hop) is not returned. Because cypher()
    # returns agtype, the query casts name to text, which gives plain strings.
    # tuples_only=True strips the column headers and the row count from psql output.
    out = pg.psql(SESSION + """
        select name::text from cypher('social', $$
            MATCH (:Person {name: 'Ada'})-[:KNOWS*2]->(p:Person) RETURN p.name
        $$) as (name agtype)
    """, database=database, tuples_only=True)
    # Step 4. psql also prints the LOAD and SET command tags, which are not
    # results. Drop them and the blank lines, and keep the values.
    names = [line for line in out.splitlines() if line and line not in ('LOAD', 'SET')]
    assert names == ['Linus']
    return names
