"""Calculate run metrics for issues that have children."""
from collections import defaultdict
from datetime import timezone

from safeboard.timeutil import ts

_UNFINISHED = {"failed", "cancelled", "timed_out"}
_TERMINAL = _UNFINISHED | {"succeeded"}


def calculate_umbrella_runs(issues, runs, activity):
    """Return one fixture-shaped summary per parent issue, in input issue order."""
    parent_by_child = {issue["id"]: issue.get("parentId") for issue in issues}
    parent_ids = set(parent_by_child.values())
    summaries = {
        issue["id"]: {
            "issueId": issue["id"],
            "identifier": issue["identifier"],
            "days": {},
            "reasons": {},
            "noReason": 0,
            "groups": {"notFinished": 0, "newResult": 0, "commentOnly": 0},
            "total": 0,
            "ratePercent": None,
        }
        for issue in issues
        if issue["id"] in parent_ids
    }

    result_issues_by_run = defaultdict(set)
    for entry in activity:
        run_id = entry.get("runId")
        if not run_id:
            continue
        issue_id = entry["entityId"]
        action = entry["action"]
        details = entry.get("details") or {}
        if action == "issue.created":
            result_issues_by_run[run_id].add(parent_by_child.get(issue_id))
        elif action in {"issue.document_created", "issue.document_updated"} or _status_changed(action, details):
            result_issues_by_run[run_id].add(issue_id)

    for run in runs:
        issue_id = run.get("issueId")
        status = run["status"]
        if issue_id not in summaries or status not in _TERMINAL:
            continue

        summary = summaries[issue_id]
        started = ts(run.get("startedAt") or run["createdAt"])
        day = started.astimezone(timezone.utc).date().isoformat()
        days = summary["days"]
        days[day] = days.get(day, 0) + 1

        reason = (run.get("contextSnapshot") or {}).get("wakeReason")
        if reason:
            reasons = summary["reasons"]
            reasons[reason] = reasons.get(reason, 0) + 1
        else:
            summary["noReason"] += 1

        if status in _UNFINISHED:
            group = "notFinished"
        elif issue_id in result_issues_by_run.get(run["id"], ()):
            group = "newResult"
        else:
            group = "commentOnly"
        summary["groups"][group] += 1

    for summary in summaries.values():
        groups = summary["groups"]
        total = sum(groups.values())
        summary["total"] = total
        if total:
            whole, remainder = divmod(groups["newResult"] * 100, total)
            summary["ratePercent"] = whole + int(2 * remainder >= total)

    return list(summaries.values())


def _status_changed(action, details):
    if action == "issue.updated":
        return "status" in (details.get("changes") or {})
    if action in {"issue.checked_out", "issue.released"}:
        before = (details.get("_previous") or {}).get("status")
        after = details.get("status")
        return bool(before and after and before != after)
    return False
