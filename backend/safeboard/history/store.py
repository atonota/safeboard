"""Write one snapshot per Istanbul day (contract sections 1 and 3)."""
import datetime as dt
import json
from zoneinfo import ZoneInfo

from safeboard import __version__

# No fallback to a fixed +3 hours: ZoneInfoNotFoundError stops the request.
_TZ_NAME = "Europe/Istanbul"

ISSUE_COLUMNS = (
    "issue_id", "identifier", "title", "project_id", "parent_id", "goal_id", "status",
    "priority", "labels_json", "hidden_at", "assignee_agent_id", "assignee_user_id",
    "created_at", "started_at", "completed_at", "cancelled_at", "updated_at",
    "last_activity_at", "blocked_transition_at", "blocked_owner_notified_at",
    "blocker_attention_json", "blocked_by_json", "blocks_json", "monitor_json",
    "execution_state_json", "review_attention_json", "source_missing",
    "source_missing_reason", "last_seen_day",
)
AGENT_COLUMNS = ("agent_id", "name", "role", "title", "status", "reports_to", "team", "source_missing")
PR_COLUMNS = (
    "repo", "number", "title", "state", "created_at", "merged_at", "closed_at", "labels_json",
    "base_ref", "head_ref", "checks_state", "checks_json", "first_commit_at", "is_revert",
)


def istanbul_day(at):
    """The Istanbul calendar day of a UTC moment, as YYYY-MM-DD."""
    if at.tzinfo is None:
        raise ValueError("time must carry a time zone")
    return at.astimezone(ZoneInfo(_TZ_NAME)).date().isoformat()


def utc_iso(at):
    return at.astimezone(dt.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def _value(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True) if isinstance(v, (list, dict)) else v


def _insert(conn, table, columns, snapshot_id, row):
    unknown = set(row) - set(columns)
    if unknown:
        raise ValueError(f"{table}: unknown fields {sorted(unknown)}")
    cols = ("snapshot_id",) + columns
    vals = [snapshot_id] + [_value(row.get(c)) for c in columns]
    marks = ", ".join("?" for _ in cols)
    # Contract section 2: only INSERT ... ON CONFLICT DO NOTHING.
    cur = conn.execute(f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({marks}) ON CONFLICT DO NOTHING", vals)
    if cur.rowcount != 1:
        raise ValueError(f"{table}: duplicate row in one snapshot")


def _existing(conn, day):
    return conn.execute("SELECT * FROM snapshot WHERE day = ?", (day,)).fetchone()


def write_snapshot(conn, at, issues=(), agents=(), prs=(), paperclip_version=None, paperclip_commit=None):
    """Write the snapshot of the day of `at`. Returns (created, snapshot row).

    The caller reads Paperclip and GitHub first. If a read fails the caller does
    not call this function, so no partial snapshot exists. All rows go in one
    BEGIN IMMEDIATE transaction; a second concurrent call waits, then finds the
    existing snapshot and writes nothing.
    """
    day = istanbul_day(at)
    issues, agents, prs = list(issues), list(agents), list(prs)
    conn.execute("BEGIN IMMEDIATE")
    try:
        cur = conn.execute(
            "INSERT INTO snapshot (day, taken_at, paperclip_version, paperclip_commit, collector_version,"
            " issue_count, agent_count, pr_count, source_missing_count) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"
            " ON CONFLICT(day) DO NOTHING",
            (day, utc_iso(at), paperclip_version, paperclip_commit, __version__, len(issues), len(agents),
             len(prs), sum(1 for i in issues if i.get("source_missing") == 1)),
        )
        if cur.rowcount == 0:
            row = _existing(conn, day)
            conn.execute("COMMIT")
            return False, row
        sid = cur.lastrowid
        for i in issues:
            _insert(conn, "issue_snapshot", ISSUE_COLUMNS, sid, i)
        for a in agents:
            _insert(conn, "agent_snapshot", AGENT_COLUMNS, sid, a)
        for p in prs:
            _insert(conn, "pr_snapshot", PR_COLUMNS, sid, p)
        conn.execute("COMMIT")
    except BaseException:
        if conn.in_transaction:  # SQLite may already have rolled back (disk full, I/O error)
            conn.execute("ROLLBACK")
        raise
    return True, _existing(conn, day)
