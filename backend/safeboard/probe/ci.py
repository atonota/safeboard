"""Main branch CI signal (design 13, K8 and K11)."""

RED = {"failure", "timed_out", "startup_failure"}
GREEN = {"success"}


def main_ci_root(repo, runs):
    """`runs` is newest first. The root opens when the last finished run is red."""
    red = [r for r in _latest_streak(runs)]
    if not red:
        return None
    return {
        "blocker_key": f"repo:{repo}:main:qual.main_ci_failed",
        "level": "common",
        "root_cause_code": "qual.main_ci_failed",
        "repo": repo,
        "opened_at": min(r["createdAt"] for r in red),
        "red_runs": len(red),
    }


def _latest_streak(runs):
    """Consecutive red runs from the newest one. Unfinished and cancelled runs do not count."""
    streak = []
    for run in runs or []:
        conclusion = (run.get("conclusion") or "").lower()
        if conclusion in RED:
            streak.append(run)
        elif conclusion in GREEN:
            break
    return streak
