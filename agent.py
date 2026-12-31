"""Question -> SQL -> safe execution, with up to two self-corrections."""
import re
import sqlite3
import time
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from llm import ask

MAX_ATTEMPTS = 3


class State(TypedDict, total=False):
    question: str
    db_path: str
    sql: str
    columns: list
    rows: list
    error: str
    attempts: int


def connect(db_path):
    db = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    allowed = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION}
    db.set_authorizer(lambda action, *_: sqlite3.SQLITE_OK if action in allowed else sqlite3.SQLITE_DENY)
    return db


def schema(db_path):
    db = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        return "\n".join(r[0] for r in db.execute("SELECT sql FROM sqlite_master WHERE type='table'"))
    finally:
        db.close()


def run_sql(db_path, sql):
    """Run one read-only query. Stops after 5 seconds and returns at most 500 rows."""
    db = connect(db_path)
    deadline = time.time() + 5
    db.set_progress_handler(lambda: int(time.time() > deadline), 10000)
    try:
        cur = db.execute(sql)  # sqlite3 refuses more than one statement
        if cur.description is None:
            raise sqlite3.DatabaseError("Only SELECT queries are allowed")
        return [c[0] for c in cur.description], cur.fetchmany(500)
    finally:
        db.close()


def extract_sql(text):
    block = re.search(r"```(?:sql)?\s*(.*?)```", text, re.S | re.I)
    return (block.group(1) if block else text).strip()


def build_graph(model=ask):
    def write_sql(state):
        system = ("You write SQLite SELECT queries. Reply with SQL only.\n"
                  "Revenue is orders.quantity * products.price.\nSchema:\n" + schema(state["db_path"]))
        user = state["question"]
        if state.get("error"):
            user += f"\n\nYour query failed.\nQuery: {state['sql']}\nError: {state['error']}\nFix it."
        return {"sql": extract_sql(model(system, user)), "attempts": state.get("attempts", 0) + 1}

    def execute(state):
        try:
            columns, rows = run_sql(state["db_path"], state["sql"])
            return {"columns": columns, "rows": rows, "error": ""}
        except (sqlite3.Error, sqlite3.Warning) as e:
            return {"error": str(e), "rows": [], "columns": []}

    def route(state):
        return "write_sql" if state["error"] and state["attempts"] < MAX_ATTEMPTS else END

    g = StateGraph(State)
    g.add_node("write_sql", write_sql)
    g.add_node("execute", execute)
    g.add_edge(START, "write_sql")
    g.add_edge("write_sql", "execute")
    g.add_conditional_edges("execute", route)
    return g.compile()
