"""Open and check the history database.

The file lives outside the repository (architecture decision, question 2).
SAFEBOARD_DATA_DIR changes the folder.
"""
import os
import sqlite3
from pathlib import Path

from safeboard import config
from safeboard.history.schema import IMMUTABLE_TABLES, TABLES, trigger_names, triggers_sql

DB_NAME = "safeboard.db"


class HistoryError(RuntimeError):
    """The database is missing a protection; the server must not start."""


def data_dir():
    """Read the folder on every call so a changed variable takes effect."""
    raw = os.environ.get("SAFEBOARD_DATA_DIR")
    d = Path(raw).expanduser() if raw else config.DATA_DIR
    d = d.resolve()
    root = config.ROOT.resolve()
    if d == root or root in d.parents:
        raise HistoryError(f"SAFEBOARD_DATA_DIR must be outside the repository: {d}")
    return d


def db_path():
    return data_dir() / DB_NAME


def connect(path=None):
    """Every connection turns on foreign keys and recursive triggers (contract, common rules).

    isolation_level=None: the code opens its own transactions (BEGIN IMMEDIATE).
    """
    path = Path(path) if path else db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=30, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA recursive_triggers = ON")
    return conn


def _norm(sql):
    return " ".join((sql or "").replace("IF NOT EXISTS ", "").split())


def missing_triggers(conn):
    """Names of triggers that are absent or whose text differs from the schema.

    The text is compared too: a trigger recreated under the same name with an
    empty body must not pass.
    """
    have = {r[0]: _norm(r[1]) for r in conn.execute("SELECT name, sql FROM sqlite_master WHERE type = 'trigger'")}
    want = expected_triggers()
    return [n for t in IMMUTABLE_TABLES for n in trigger_names(t) if have.get(n) != want[n]]


def expected_triggers():
    out = {}
    for stmt in triggers_sql().split("END;"):
        stmt = stmt.strip()
        if stmt:
            name = stmt.split()[5]  # CREATE TRIGGER IF NOT EXISTS <name>
            out[name] = _norm(stmt + " END")
    return out


def database_dir(conn):
    """The folder of the file this connection really uses."""
    for row in conn.execute("PRAGMA database_list"):
        if row[1] == "main" and row[2]:
            return Path(row[2]).resolve().parent
    raise HistoryError("history database has no file")


def verify(conn):
    """Contract section 2: one missing trigger stops the server."""
    missing = missing_triggers(conn)
    if missing:
        raise HistoryError("missing immutability triggers: " + ", ".join(missing))


def init(path=None):
    """Create a new database, or open an existing one and check its triggers.

    Triggers are created only together with the tables of a new database. A
    trigger that was dropped later is not recreated: the check fails instead.
    """
    conn = connect(path)
    try:
        fresh = conn.execute("SELECT count(*) FROM sqlite_master WHERE name = 'snapshot'").fetchone()[0] == 0
        if fresh:
            conn.executescript("BEGIN;" + TABLES + triggers_sql() + "COMMIT;")
        have = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        absent = [t for t in IMMUTABLE_TABLES if t not in have]
        if absent:
            raise HistoryError("missing history tables: " + ", ".join(absent))
        verify(conn)
    except BaseException:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        conn.close()
        raise
    return conn
