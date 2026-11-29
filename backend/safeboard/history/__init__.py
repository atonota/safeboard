"""History: the SQLite database, its immutable tables, day snapshots and backups.

Contract: AJA-2047 (document "contract"). Architecture: AJA-2028.
"""
from safeboard.history.backup import backup
from safeboard.history.db import HistoryError, connect, data_dir, database_dir, db_path, init, verify
from safeboard.history.store import istanbul_day, write_snapshot


def take_snapshot(conn, at, **rows):
    """Write the day's snapshot. Back up only when a new snapshot was written.

    Contract section 5: a repeated call of the same day takes no new backup and
    answers backup=None. The backup goes beside the connection's own file.
    """
    folder = database_dir(conn)  # resolved before writing, so it cannot fail after the commit
    created, row = write_snapshot(conn, at, **rows)
    return {"created": created, "snapshotId": row["id"], "day": row["day"], "takenAt": row["taken_at"],
            "backup": backup(conn, folder, row["day"]) if created else None}


__all__ = ["HistoryError", "backup", "connect", "data_dir", "db_path", "init", "istanbul_day",
           "take_snapshot", "verify", "write_snapshot"]
