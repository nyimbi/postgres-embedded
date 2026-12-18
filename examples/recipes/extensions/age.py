"""age: Apache AGE graph database queries (openCypher inside PostgreSQL).

Use it when the data is a graph of people, accounts or devices and the
questions are about paths between nodes, such as "who knows whom two hops
away". Graphs live beside relational tables and are queried with cypher().
"""

SESSION = """
    LOAD 'age';
    SET search_path = ag_catalog, "$user", public;
"""


def run(pg, database):
    pg.create_extension('age', database=database)
    pg.psql(SESSION + """
        select create_graph('social');
        select * from cypher('social', $$
            CREATE (:Person {name: 'Ada'})-[:KNOWS]->(:Person {name: 'Grace'})
                   -[:KNOWS]->(:Person {name: 'Linus'})
        $$) as (v agtype);
    """, database=database)

    # Friends of friends of Ada. agtype values come back as JSON-style text.
    # psql prints the agtype text, one value per line, with JSON quoting.
    out = pg.psql(SESSION + """
        select name::text from cypher('social', $$
            MATCH (:Person {name: 'Ada'})-[:KNOWS*2]->(p:Person) RETURN p.name
        $$) as (name agtype)
    """, database=database, tuples_only=True)
    # psql also prints the LOAD and SET command tags; the rest are the values.
    names = [line for line in out.splitlines() if line and line not in ('LOAD', 'SET')]
    assert names == ['Linus']
    return names
