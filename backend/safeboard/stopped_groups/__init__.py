"""Group open issues by the cause and time of their latest completed run."""

import datetime as dt
from typing import Iterable, Mapping

from ..timeutil import ts

WINDOW_SECONDS = 600
CLOSED_ISSUE_STATUSES = {"done", "cancelled"}
STOPPED_RUN_STATUSES = {"failed", "timed_out"}
FINISHED_RUN_STATUSES = STOPPED_RUN_STATUSES | {"succeeded", "cancelled"}
EARLIEST = dt.datetime.min.replace(tzinfo=dt.timezone.utc)


def _utc(value):
    timestamp = ts(value)
    if timestamp is None:
        return None
    if timestamp.tzinfo is None:
        return timestamp.replace(tzinfo=dt.timezone.utc)
    return timestamp.astimezone(dt.timezone.utc)


def _format_utc(timestamp):
    if timestamp is None:
        return None
    timespec = "microseconds" if timestamp.microsecond % 1000 else "milliseconds"
    return timestamp.isoformat(timespec=timespec).replace("+00:00", "Z")


def group_stopped_issues(issues: Iterable[Mapping], runs: Iterable[Mapping]) -> list:
    """Return newest-first records from Paperclip issue and run data."""
    latest = {}
    for run in runs:
        issue_id = run.get("issueId")
        if not issue_id or run["status"] not in FINISHED_RUN_STATUSES:
            continue

        finished_at = _utc(run.get("finishedAt"))
        created_at = _utc(run.get("createdAt"))
        # A terminal run can lack its finish time. Use creation only to rank it.
        rank = (finished_at or created_at or EARLIEST, created_at or EARLIEST, run.get("id", ""))
        if issue_id not in latest or rank > latest[issue_id][0]:
            latest[issue_id] = (rank, run, finished_at)

    stopped = {}
    for issue in issues:
        issue_id = issue["id"]
        if issue["status"] in CLOSED_ISSUE_STATUSES or issue_id not in latest:
            continue
        _, run, finished_at = latest[issue_id]
        if run["status"] in STOPPED_RUN_STATUSES:
            stopped[issue_id] = (finished_at, run.get("errorCode"), issue)

    ordered = sorted(
        stopped.values(),
        key=lambda item: (item[0] or EARLIEST, item[2]["identifier"], item[2]["id"]),
    )
    records = []
    windows = {}
    for finished_at, error_code, issue in ordered:
        stopped_at = _format_utc(finished_at)
        entry = {"identifier": issue["identifier"], "title": issue["title"], "stoppedAt": stopped_at}
        window = windows.get(error_code) if error_code and finished_at is not None else None

        if window is not None:
            first, record = window
            if finished_at - first <= dt.timedelta(seconds=WINDOW_SECONDS):
                record["issues"].append(entry)
                record["count"] += 1
                record["lastStoppedAt"] = stopped_at
                continue

        record = {
            "errorCode": error_code,
            "count": 1,
            "issues": [entry],
            "firstStoppedAt": stopped_at,
            "lastStoppedAt": stopped_at,
        }
        records.append(record)
        if error_code and finished_at is not None:
            windows[error_code] = (finished_at, record)

    records.sort(key=lambda record: _utc(record["lastStoppedAt"]) or EARLIEST, reverse=True)
    return records
