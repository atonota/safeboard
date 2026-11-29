"""Read-only Paperclip API client."""
import json
import urllib.request

from safeboard import config


def get(path):
    with urllib.request.urlopen(config.API + path, timeout=20) as r:
        d = json.load(r)
    return d if isinstance(d, list) else d.get("items", d)


def all_issues():
    return get(f"/companies/{config.COMPANY}/issues?limit=5000")


def project_issues(issues):
    return [i for i in issues if i.get("projectId") == config.PROJECT]


def all_agents():
    return get(f"/companies/{config.COMPANY}/agents")


def recent_runs():
    runs = get(f"/companies/{config.COMPANY}/heartbeat-runs?limit=1000&summary=true")
    if any(run.get("redacted") for run in runs):
        raise ValueError("Paperclip run context is restricted")
    return [
        {**run, "issueId": run.get("issueId") or (run.get("contextSnapshot") or {}).get("issueId")}
        for run in runs
    ]


def issue_activity(issue_id):
    return get(f"/issues/{issue_id}/activity")
