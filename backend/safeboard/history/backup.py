"""Back up the database after a new snapshot (architecture decision, question 2).

The copy is made with the SQLite backup API, never by copying the file. Only
the last 30 days of backups are kept. There is no timer: the caller runs this
right after a new snapshot.
"""
import datetime as dt
import os
import re
import sqlite3

KEEP_DAYS = 30
_NAME = re.compile(r"^safeboard-(\d{4}-\d{2}-\d{2})\.db$")


def backup(conn, data_dir, day, keep_days=KEEP_DAYS):
    """Write backups/safeboard-<day>.db and drop backups older than keep_days.

    Returns the contract's `backup` object: {"ok": true, "file": ...} or
    {"ok": false, "error": ...}. A failed backup does not undo the snapshot.
    """
    folder = data_dir / "backups"
    name = f"safeboard-{day}.db"
    tmp = folder / (name + ".tmp")
    try:
        folder.mkdir(parents=True, exist_ok=True)
        if tmp.exists():
            tmp.unlink()
        dst = sqlite3.connect(str(tmp))
        try:
            conn.backup(dst)
        finally:
            dst.close()
        os.replace(tmp, folder / name)  # a half-written file never carries the final name
        prune(folder, day, keep_days)
    except Exception as e:
        try:
            tmp.unlink()
        except OSError:
            pass
        return {"ok": False, "error": str(e)}
    return {"ok": True, "file": f"backups/{name}"}


def prune(folder, day, keep_days=KEEP_DAYS):
    """Keep backups of `day` and the keep_days - 1 days before it."""
    oldest = dt.date.fromisoformat(day) - dt.timedelta(days=keep_days - 1)
    removed = []
    for p in sorted(folder.iterdir()):
        m = _NAME.match(p.name)
        if m and dt.date.fromisoformat(m.group(1)) < oldest:
            p.unlink()
            removed.append(p.name)
    return removed
