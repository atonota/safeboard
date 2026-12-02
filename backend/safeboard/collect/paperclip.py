"""Read-only Paperclip API client."""
import json
import urllib.parse
import urllib.request

from safeboard import config


def get(path):
    with urllib.request.urlopen(config.API + path, timeout=20) as r:
        d = json.load(r)
    return d.get("items", d) if isinstance(d, dict) else d


def all_issues():
    return _records(get(f"/companies/{config.COMPANY}/issues?limit=5000"))


def _records(data):
    if not isinstance(data, list) or any(not isinstance(row, dict) for row in data):
        raise ValueError("Paperclip response is not a list of records")
    return data


def project_issues(issues):
    return [i for i in issues if i.get("projectId") == config.PROJECT]


def all_agents():
    return get(f"/companies/{config.COMPANY}/agents")


def recent_runs():
    runs = _records(get(f"/companies/{config.COMPANY}/heartbeat-runs?limit=1000&summary=true"))
    if any(run.get("redacted") for run in runs):
        raise ValueError("Paperclip run context is restricted")
    for run in runs:
        context = run.get("contextSnapshot")
        if context is not None and not isinstance(context, dict):
            raise ValueError("Paperclip run context is not an object")
        run["issueId"] = (context or {}).get("issueId") or run.get("issueId")
    return runs


def heartbeat_runs(limit):
    """The most recent runs of the company, newest first."""
    return get(f"/companies/{config.COMPANY}/heartbeat-runs?limit={int(limit)}")


def issue_activity(issue_id):
    return get(f"/issues/{urllib.parse.quote(str(issue_id), safe='')}/activity")
