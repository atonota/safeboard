"""Tables of the history database (contract AJA-2047, section 1).

Six tables only ever receive new rows. Triggers stop UPDATE and DELETE on them
(section 2), so a bug in the code cannot change a stored record.
"""

IMMUTABLE_TABLES = (
    "snapshot",
    "issue_snapshot",
    "agent_snapshot",
    "pr_snapshot",
    "status_event",
    "collect_run",
)

TABLES = """
CREATE TABLE IF NOT EXISTS snapshot (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    day TEXT NOT NULL UNIQUE,
    taken_at TEXT NOT NULL,
    paperclip_version TEXT,
    paperclip_commit TEXT,
    collector_version TEXT,
    issue_count INTEGER NOT NULL DEFAULT 0,
    agent_count INTEGER NOT NULL DEFAULT 0,
    pr_count INTEGER NOT NULL DEFAULT 0,
    source_missing_count INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS issue_snapshot (
    snapshot_id INTEGER NOT NULL REFERENCES snapshot(id),
    issue_id TEXT NOT NULL,
    identifier TEXT,
    title TEXT,
    project_id TEXT,
    parent_id TEXT,
    goal_id TEXT,
    status TEXT,
    priority TEXT,
    labels_json TEXT,
    hidden_at TEXT,
    assignee_agent_id TEXT,
    assignee_user_id TEXT,
    created_at TEXT,
    started_at TEXT,
    completed_at TEXT,
    cancelled_at TEXT,
    updated_at TEXT,
    last_activity_at TEXT,
    blocked_transition_at TEXT,
    blocked_owner_notified_at TEXT,
    blocker_attention_json TEXT,
    blocked_by_json TEXT,
    blocks_json TEXT,
    monitor_json TEXT,
    execution_state_json TEXT,
    review_attention_json TEXT,
    source_missing INTEGER NOT NULL DEFAULT 0 CHECK (source_missing IN (0, 1)),
    source_missing_reason TEXT CHECK (source_missing_reason IN ('not_found', 'out_of_scope')),
    last_seen_day TEXT,
    PRIMARY KEY (snapshot_id, issue_id)
);

CREATE TABLE IF NOT EXISTS agent_snapshot (
    snapshot_id INTEGER NOT NULL REFERENCES snapshot(id),
    agent_id TEXT NOT NULL,
    name TEXT,
    role TEXT,
    title TEXT,
    status TEXT,
    reports_to TEXT,
    team TEXT,
    source_missing INTEGER NOT NULL DEFAULT 0 CHECK (source_missing IN (0, 1)),
    PRIMARY KEY (snapshot_id, agent_id)
);

CREATE TABLE IF NOT EXISTS pr_snapshot (
    snapshot_id INTEGER NOT NULL REFERENCES snapshot(id),
    repo TEXT NOT NULL,
    number INTEGER NOT NULL,
    title TEXT,
    state TEXT CHECK (state IN ('OPEN', 'MERGED', 'CLOSED')),
    created_at TEXT,
    merged_at TEXT,
    closed_at TEXT,
    labels_json TEXT,
    base_ref TEXT,
    head_ref TEXT,
    checks_state TEXT CHECK (checks_state IN ('SUCCESS', 'FAILURE', 'PENDING', 'NONE')),
    checks_json TEXT,
    first_commit_at TEXT,
    is_revert INTEGER NOT NULL DEFAULT 0 CHECK (is_revert IN (0, 1)),
    PRIMARY KEY (snapshot_id, repo, number)
);

CREATE TABLE IF NOT EXISTS status_event (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    activity_id TEXT NOT NULL UNIQUE,
    issue_id TEXT NOT NULL,
    identifier TEXT,
    kind TEXT NOT NULL CHECK (kind IN ('created', 'status_changed', 'blockers_updated')),
    from_status TEXT,
    to_status TEXT,
    details_json TEXT,
    occurred_at TEXT NOT NULL,
    actor_type TEXT,
    actor_id TEXT,
    run_id TEXT,
    recorded_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS collect_run (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at TEXT NOT NULL,
    finished_at TEXT NOT NULL,
    cutoff_at TEXT,
    issues_listed INTEGER,
    hidden_issues_read INTEGER,
    issues_read INTEGER,
    events_inserted INTEGER,
    events_duplicate INTEGER,
    max_concurrency INTEGER CHECK (max_concurrency BETWEEN 1 AND 4),
    collector_version TEXT,
    CHECK (finished_at >= started_at)
);
"""


def trigger_names(table):
    return (f"{table}_no_update", f"{table}_no_delete")


def triggers_sql():
    parts = []
    for t in IMMUTABLE_TABLES:
        up, de = trigger_names(t)
        parts.append(
            f"CREATE TRIGGER IF NOT EXISTS {up} BEFORE UPDATE ON {t}\n"
            f"BEGIN SELECT RAISE(ABORT, 'immutable table: {t}'); END;\n"
            f"CREATE TRIGGER IF NOT EXISTS {de} BEFORE DELETE ON {t}\n"
            f"BEGIN SELECT RAISE(ABORT, 'immutable table: {t}'); END;\n"
        )
    return "\n".join(parts)
