"""age: Apache AGE graph database queries (openCypher inside PostgreSQL).

Builds a small company graph, then queries it five ways: label counts,
two-hop friends, a variable-length traversal, per-company aggregation and a
property filter, before updating and deleting nodes.
The walkthrough is in README.md.
"""

import postgres_embedded

# Each psql call is a new session, so every statement that touches the graph
# starts with this preamble. LOAD 'age' loads the AGE library into the session
# and search_path puts ag_catalog first, so cypher() and create_graph() resolve
# without a schema prefix. QUIET drops the LOAD/SET command tags from output.
SESSION = """
\\set QUIET on
LOAD 'age';
SET search_path = ag_catalog, "$user", public;
"""


def _cypher(pg, database, query, columns):
    """Run one openCypher query and return its rows as text lines.

    cypher() needs a dollar-quoted query and a column definition; the caller
    names the columns it returns.
    """
    out = pg.psql(SESSION + f"""
        select * from cypher('social', $cy$ {query} $cy$) as ({columns});
    """, database=database, tuples_only=True)
    return [line for line in out.splitlines() if line.strip()]


def run(pg, database):
    # Step 1. Load the extension into the recipe's own database.
    pg.create_extension('age', database=database)

    # Step 2. Create the graph. A graph is a schema of vertex and edge tables,
    # so it lives beside ordinary SQL tables in the same database.
    pg.psql(SESSION + "select create_graph('social');", database=database)

    # Step 3. Populate it: five people, three companies, and edges that carry
    # their own properties (since, role). One CREATE statement can hold
    # several patterns; each returns no rows.
    pg.psql(SESSION + """
        select * from cypher('social', $$
            CREATE (ada:Person   {name: 'Ada',   born: 1815}),
                   (grace:Person {name: 'Grace', born: 1906}),
                   (linus:Person {name: 'Linus', born: 1969}),
                   (marg:Person  {name: 'Margaret', born: 1936}),
                   (barb:Person  {name: 'Barbara', born: 1938}),
                   (acme:Company {name: 'Acme'}),
                   (navy:Company {name: 'Navy'}),
                   (mit:Company  {name: 'MIT'}),
                   (ada)-[:KNOWS {since: 1840}]->(grace),
                   (grace)-[:KNOWS {since: 1950}]->(linus),
                   (marg)-[:KNOWS {since: 1965}]->(barb),
                   (ada)-[:WORKS_AT {role: 'analyst'}]->(acme),
                   (grace)-[:WORKS_AT {role: 'engineer'}]->(navy),
                   (linus)-[:WORKS_AT {role: 'engineer'}]->(mit),
                   (marg)-[:WORKS_AT {role: 'lead'}]->(navy)
        $$) as (v agtype);
    """, database=database)

    # Step 4. Count by label. MATCH (p:Person) visits only Person vertices, and
    # count(*) aggregates them into one agtype row.
    people = _cypher(pg, database, "MATCH (p:Person) RETURN count(p)", "total agtype")
    assert people == ['5'], people

    # Step 5. Friends of friends of Ada: [:KNOWS*2] means exactly two edges, so
    # Grace (one hop) is excluded and Linus is returned.
    names = _cypher(pg, database,
                    "MATCH (:Person {name: 'Ada'})-[:KNOWS*2]->(p:Person) RETURN p.name",
                    "name agtype")
    assert names == ['"Linus"'], names

    # Step 6. A variable-length walk, 1 to 3 hops, undirected (no arrow), so it
    # reaches Ada's own component from either direction. DISTINCT collapses the
    # paths that arrive at the same person twice.
    reachable = _cypher(pg, database,
                        "MATCH (:Person {name: 'Ada'})-[:KNOWS*1..3]-(p:Person) "
                        "RETURN DISTINCT p.name ORDER BY p.name",
                        "name agtype")
    assert reachable == ['"Grace"', '"Linus"'], reachable

    # Step 7. Aggregate over edges: how many people work at each company.
    per_company = _cypher(pg, database,
                          "MATCH (p:Person)-[:WORKS_AT]->(c:Company) "
                          "RETURN c.name, count(p) ORDER BY c.name",
                          "company agtype, n agtype")
    # psql joins columns with '|' in unaligned mode
    assert per_company == ['"Acme"|1', '"MIT"|1', '"Navy"|2'], per_company

    # Step 8. Filter on a vertex property. WHERE works on agtype values, and
    # the integer is compared without a cast.
    after_1950 = _cypher(pg, database,
                         "MATCH (p:Person) WHERE p.born > 1950 RETURN p.name ORDER BY p.name",
                         "name agtype")
    assert after_1950 == ['"Linus"'], after_1950

    # Step 9. Update in place, then delete: SET adds a property, DETACH DELETE
    # removes a vertex together with its edges (plain DELETE would refuse while
    # an edge still points at it).
    _cypher(pg, database,
            "MATCH (p:Person {name: 'Ada'}) SET p.title = 'Countess' RETURN p.title",
            "title agtype")
    _cypher(pg, database, "MATCH (p:Person {name: 'Linus'}) DETACH DELETE p", "v agtype")
    remaining = _cypher(pg, database, "MATCH (p:Person) RETURN count(p)", "total agtype")
    assert remaining == ['4'], remaining

    return {'people': people[0], 'reachable': reachable}


if __name__ == '__main__':
    with postgres_embedded.get_server() as pg:
        with pg.new_database(prefix='recipe') as database:
            print(run(pg, database))
