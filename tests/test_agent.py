import sqlite3

import pytest

from agent import build_graph, run_sql
from evaluate import CASES
from seed import build


@pytest.fixture
def db(tmp_path):
    path = str(tmp_path / "shop.db")
    build(path)
    return path


@pytest.mark.parametrize("sql", ["DELETE FROM orders", "DROP TABLE orders",
                                 "UPDATE products SET price=0", "SELECT 1; DELETE FROM orders",
                                 "ATTACH DATABASE 'x.db' AS x", "PRAGMA journal_mode=WAL"])
def test_writes_are_blocked(db, sql):
    with pytest.raises((sqlite3.Error, sqlite3.Warning)):
        run_sql(db, sql)
    assert run_sql(db, "SELECT COUNT(*) FROM orders")[1][0][0] == 1000


def test_agent_fixes_its_own_error(db):
    replies = iter(["SELECT nope FROM customers", "```sql\nSELECT COUNT(*) FROM customers\n```"])
    out = build_graph(lambda s, u: next(replies)).invoke({"question": "count", "db_path": db})
    assert out["rows"] == [(100,)] and out["attempts"] == 2


def test_agent_gives_up_after_three_tries(db):
    out = build_graph(lambda s, u: "SELECT nope").invoke({"question": "x", "db_path": db})
    assert out["attempts"] == 3 and out["error"]


def test_reference_queries_run(db):
    for _, sql in CASES:
        assert run_sql(db, sql)[1]
