"""Calculate run metrics for issues that have children."""
from bisect import bisect_left
from collections import defaultdict
from datetime import timezone

from safeboard.timeutil import ts

_EMPTY_GROUPS = {"notFinished": 0, "newResult": 0, "commentOnly": 0}
_UNFINISHED = {"failed", "cancelled", "timed_out"}
_TERMINAL = _UNFINISHED | {"succeeded"}
_DOCUMENT_ACTIONS = {"issue.document_created", "issue.document_updated"}
ACTIVITY_ACTIONS = _DOCUMENT_ACTIONS | {"issue.created", "issue.updated", "issue.checked_out"}


def calculate_umbrella_runs(issues, runs, activity):
    """Return one fixture-shaped summary per parent issue, in input issue order."""
    parent_by_child = {issue["id"]: issue.get("parentId") for issue in issues}
    parent_ids = set(parent_by_child.values())
    summaries = {
        issue["id"]: {
            "issueId": issue["id"],
            "identifier": issue["identifier"],
            "days": {},
            "dailyGroups": {},
            "reasons": {},
            "noReason": 0,
            "groups": _EMPTY_GROUPS.copy(),
            "total": 0,
            "missingPriorStatusCount": 0,
            "ratePercent": None,
        }
        for issue in issues
        if issue["id"] in parent_ids
    }

    result_issues_by_run = defaultdict(set)
    history = defaultdict(list)
    final_status = {}
    for entry in activity:
        run_id = entry.get("runId")
        issue_id = entry["entityId"]
        action = entry["action"]
        if run_id and action == "issue.created":
            result_issues_by_run[run_id].add(parent_by_child.get(issue_id))
        elif run_id and action in _DOCUMENT_ACTIONS:
            result_issues_by_run[run_id].add(issue_id)

        if issue_id in summaries:
            after = _status_after(action, entry.get("details") or {})
            if after:
                position = (ts(entry["createdAt"]), entry.get("id", ""))
                history[issue_id].append((*position, after))
                if run_id:
                    key = (issue_id, run_id)
                    if key not in final_status or position > final_status[key][:2]:
                        final_status[key] = (*position, after)

    for events in history.values():
        events.sort()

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
        else:
            status_changed = False
            last_event = final_status.get((issue_id, run["id"]))
            events = history[issue_id]
            # The one-element key excludes status records at the exact start time.
            previous_index = bisect_left(events, (started,)) - 1
            if previous_index < 0:
                summary["missingPriorStatusCount"] += 1
            elif last_event:
                before, after = events[previous_index][2], last_event[2]
                status_changed = after != "in_progress" and after != before
            has_result = status_changed or issue_id in result_issues_by_run.get(run["id"], ())
            group = "newResult" if has_result else "commentOnly"
        summary["groups"][group] += 1
        daily_groups = summary["dailyGroups"]
        if day not in daily_groups:
            daily_groups[day] = _EMPTY_GROUPS.copy()
        daily_groups[day][group] += 1

    for summary in summaries.values():
        groups = summary["groups"]
        total = sum(groups.values())
        summary["total"] = total
        if total:
            summary["ratePercent"] = rounded_rate_percent(groups["newResult"], total)

    return list(summaries.values())


def rounded_rate_percent(new_results, total):
    """Round a percentage to the nearest integer, with ties rounding up."""
    whole, remainder = divmod(new_results * 100, total)
    return whole + int(2 * remainder >= total)


def _status_after(action, details):
    if action == "issue.updated":
        change = (details.get("changes") or {}).get("status")
        return change.get("to") if change is not None else details.get("status")
    if action in {"issue.created", "issue.checked_out"}:
        return details.get("status")
    return None
