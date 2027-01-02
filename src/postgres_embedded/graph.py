"""Apache AGE helpers: create graphs, inspect labels, run Cypher.

These are :class:`~postgres_embedded.PostgresServer` methods (attached when the
package imports this module). AGE lives in the ``ag_catalog`` schema and needs
it on ``search_path``, which every helper here sets for its own session.

Graph and label names are used as SQL identifiers, so they are restricted to
plain identifiers rather than quoted blindly.
"""

from typing import Dict, List, Optional
import re
import subprocess

from ._commands import executable
from .postgres_server import PostgresServer, _quote_ident

_IDENT_RE = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')

_SEARCH_PATH = 'set search_path = ag_catalog, "$user", public;'


def _graph_name(name : str) -> str:
    if not isinstance(name, str) or not _IDENT_RE.match(name):
        raise ValueError(f'graph name must be an identifier, got {name!r}')
    return name


def _ensure_age(self : PostgresServer) -> None:
    if 'age' in self.installed_extensions():
        return
    self.psql(_SEARCH_PATH + ' create extension if not exists age;', on_error_stop=True)


def create_graph(self : PostgresServer, name : str) -> str:
    """Create an AGE graph (a schema of label tables), or return it if it exists."""
    graph = _graph_name(name)
    _ensure_age(self)
    if graph_exists(self, graph):
        return graph
    self.psql(_SEARCH_PATH + " select create_graph(:'graph');",
              variables={'graph': graph}, tuples_only=True, on_error_stop=True)
    return graph


def graph_exists(self : PostgresServer, name : str) -> bool:
    """Whether an AGE graph with this name exists."""
    _ensure_age(self)
    out = self.psql(
        "select count(*) from ag_catalog.ag_graph where name = :'graph';",
        variables={'graph': _graph_name(name)}, tuples_only=True)
    return out.strip() == '1'


def graph_labels(self : PostgresServer, name : str) -> Dict[str, int]:
    """Label name -> row count, for one graph.

    Reads ``ag_catalog.ag_label`` and counts each label table, so it is O(rows)
    per label -- use it for inspection, not on a hot path.
    """
    graph = _graph_name(name)
    if not graph_exists(self, graph):
        raise ValueError(f'graph {graph!r} does not exist')
    rows = self.psql(
        "select name from ag_catalog.ag_label "
        "where graph = (select graphid from ag_catalog.ag_graph where name = :'graph') "
        "order by 1;", variables={'graph': graph}, tuples_only=True).split()
    counts = {}
    for label in rows:
        sql = f'select count(*) from {_quote_ident(graph)}.{_quote_ident(label)};'
        counts[label] = int(self.psql(sql, tuples_only=True).strip())
    return counts


def cypher(self : PostgresServer, graph : str, query : str,
           columns : str = '(v agtype)', *, params: Optional[dict] = None) -> List[str]:
    '''Run one Cypher query and return its rows as text.

    Args:
        graph: graph name, as created by :meth:`create_graph`.
        query: Cypher, e.g. ``MATCH (n:Person) RETURN n.name``.
        columns: the column definition AGE requires, e.g. ``'(name agtype)'``.
            One column keeps each row on one line; with several, rows come back
            as the raw psql table.
        params: optional dict passed as AGE cypher parameters (3rd arg). When
            provided, values are bound by the DB driver (no string interpolation).

    Returns:
        One string per row (``tuples_only`` output).
    '''
    graph = _graph_name(graph)
    if not graph_exists(self, graph):
        raise ValueError(f'graph {graph!r} does not exist')
    tag = '$cy$'
    counter = 0
    while tag in query:
        counter += 1
        tag = f'$cy{counter}$'
    if params is not None:
        # AGE requires LOAD in session; execute() uses cached connection.
        self.execute("load 'age';")
        self.execute("set search_path = ag_catalog, \"$user\", public;")
        import json as _json
        rows = self.execute(
            f"select * from cypher('{graph}', {tag}{query}{tag}, %s) as {columns};",
            [_json.dumps(params)])
        out_lines = []
        for row in rows:
            if isinstance(row, dict):
                if len(row) == 1:
                    out_lines.append(str(next(iter(row.values()))))
                else:
                    out_lines.append('|'.join(str(v) for v in row.values()))
            else:
                out_lines.append(str(row))
        return [line for line in out_lines if line.strip()]
    out = self.psql(
        "\\set QUIET on\n"
        "load 'age';\n"
        + _SEARCH_PATH
        + f" select * from cypher('{graph}', {tag}{query}{tag}) as {columns};",
        tuples_only=True, on_error_stop=True)
    return [line for line in out.splitlines() if line.strip()]


for _function in (create_graph, graph_exists, graph_labels, cypher):
    setattr(PostgresServer, _function.__name__, _function)
