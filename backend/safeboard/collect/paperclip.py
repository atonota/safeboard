"""Read-only Paperclip API client."""
import json
import urllib.parse
import urllib.request
from urllib.parse import urlencode

from safeboard import config


def _read(path):
    with urllib.request.urlopen(config.API + path, timeout=20) as response:
        body = json.load(response)
        headers = response.headers
    return (body.get("items", body) if isinstance(body, dict) else body), headers


def get(path):
    return _read(path)[0]


def read_all_issues():
    """Return the issues read and whether Paperclip confirmed the final page."""
    path = f"/companies/{config.COMPANY}/issues"
    query = {"limit": 1000, "sortField": "id", "sortDir": "asc"}
    issues = {}
    while True:
        try:
            page, headers = _read(f"{path}?{urlencode(query)}")
            if not isinstance(page, list):
                raise ValueError("Paperclip issue page is not a list")
            page_by_id = {issue["id"]: issue for issue in page}
        except (OSError, ValueError, KeyError, TypeError):
            if "afterId" not in query:
                raise
            return list(issues.values()), False
        if len(page_by_id) != len(page) or issues.keys() & page_by_id.keys():
            return list(issues.values()), False
        issues.update(page_by_id)
        has_more = headers.get("X-Paperclip-Has-More")
        if has_more != "true":
            return list(issues.values()), has_more == "false"
        next_id = headers.get("X-Paperclip-Next-After-Id")
        if not page or not next_id or next_id != page[-1]["id"]:
            return list(issues.values()), False
        query["afterId"] = next_id


def all_issues():
    issues, complete = read_all_issues()
    if not complete:
        raise ValueError("Paperclip issue list is incomplete")
    return issues


def project_issues(issues):
    return [i for i in issues if i.get("projectId") == config.PROJECT]


def all_agents():
    return get(f"/companies/{config.COMPANY}/agents")


def recent_runs():
    runs = get(f"/companies/{config.COMPANY}/heartbeat-runs?limit=1000&summary=true")
    if any(run.get("redacted") for run in runs):
        raise ValueError("Paperclip run context is restricted")
    return [
        {**run, "issueId": (run.get("contextSnapshot") or {}).get("issueId")}
        for run in runs
    ]


def heartbeat_runs(limit):
    """The most recent runs of the company, newest first."""
    return get(f"/companies/{config.COMPANY}/heartbeat-runs?limit={int(limit)}")


def issue_activity(issue_id):
    return get(f"/issues/{urllib.parse.quote(str(issue_id), safe='')}/activity")
