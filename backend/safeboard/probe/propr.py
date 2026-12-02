"""The three ProPR signals (design 7.2). The collector hands the raw answers in."""
import datetime as dt

from safeboard.timeutil import ts

LABEL = "auto-merge"
RED = {"FAILURE", "ERROR", "CANCELLED", "TIMED_OUT", "ACTION_REQUIRED", "STARTUP_FAILURE"}
GREEN = {"SUCCESS", "SKIPPED", "NEUTRAL"}
UNVERIFIED = "ProPR kurulumu doğrulanamadı."
EMPTY_THRESHOLD = "Birleşmeyen hazır PR eşiği boş. Bu sinyal okunmadı."


def has_label(pr):
    return any(label.get("name") == LABEL for label in pr.get("labels") or [])


def is_open(pr):
    return pr.get("state") == "OPEN" and not pr.get("merged")


def ci_green(pr):
    states = [(c.get("conclusion") or c.get("state") or c.get("status") or "").upper() for c in pr.get("statusCheckRollup") or []]
    return bool(states) and all(s in GREEN for s in states)


def is_ready(pr):
    """Approved, CI green, no conflict and the `auto-merge` label. Still open."""
    return is_open(pr) and pr.get("reviewDecision") == "APPROVED" and pr.get("mergeable") == "MERGEABLE" and ci_green(pr) and has_label(pr)


def labelled_at(pr):
    """Time of the last `auto-merge` label event (K11)."""
    times = [ts(e["createdAt"]) for e in pr.get("labelEvents") or [] if e.get("label") == LABEL and e.get("createdAt")]
    return max(times) if times else None


def stalled(prs, threshold_minutes, now):
    """Ready pull requests that waited at least the threshold. Empty threshold reads nothing."""
    if threshold_minutes is None:
        return []
    limit = dt.timedelta(minutes=threshold_minutes)
    out = []
    for pr in prs:
        at = labelled_at(pr) if is_ready(pr) else None
        if at is not None and now - at >= limit:
            out.append((pr, at))
    return out


def installation_state(installations, app_slug):
    """`installed`, `missing` or `unknown`.

    A personal account reads the organisation's app list. It cannot read which
    repositories a `selected` installation covers. That case stays `unknown`.
    """
    if installations is None or not app_slug:
        return "unknown"
    mine = [i for i in installations if i.get("app_slug") == app_slug and not i.get("suspended_at")]
    if not mine:
        return "missing"
    if any(i.get("repository_selection") == "all" for i in mine):
        return "installed"
    return "unknown"


def propr_root(repo, workflow_present, install_state, prs, threshold_minutes, now):
    """Shared root `propr:<repo>:access`, or None when no signal holds.

    `workflow_present` and `prs` are None when their source could not be read.
    """
    signals = []
    if workflow_present is False:
        signals.append({"signal": "workflow_file", "code": "gate.missing_propr_workflow", "started_at": now})
    if install_state == "missing":
        signals.append({"signal": "app_installation", "code": "gate.propr_access", "started_at": now})
    late = stalled(prs or [], threshold_minutes, now)
    if late:
        signals.append({
            "signal": "ready_pr_stalled",
            "code": "gate.propr_merge_stalled",
            "started_at": min(at for _, at in late),
            "pull_requests": sorted(pr["number"] for pr, _ in late),
        })
    if not signals:
        return None
    waiting = sorted(pr["number"] for pr in prs or [] if is_open(pr) and has_label(pr))
    return {
        "blocker_key": f"propr:{repo}:access",
        "level": "common",
        "root_cause_code": "gate.propr_access",
        "repo": repo,
        "opened_at": min(s["started_at"] for s in signals),
        "signals": signals,
        "pull_requests": waiting,
    }
