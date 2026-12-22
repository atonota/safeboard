"""Read-only Paperclip API client."""
import json
import urllib.parse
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


def heartbeat_runs(limit):
    """The most recent runs of the company, newest first."""
    return get(f"/companies/{config.COMPANY}/heartbeat-runs?limit={int(limit)}")


def issue_activity(issue_id):
    return get(f"/issues/{urllib.parse.quote(str(issue_id), safe='')}/activity")


def run_log(run_id, page_bytes=262144, max_pages=16):
    """The full log of one run, read page by page."""
    path = f"/heartbeat-runs/{urllib.parse.quote(str(run_id), safe='')}/log"
    parts, offset = [], 0
    for _ in range(max_pages):
        page = get(f"{path}?offset={offset}&limitBytes={int(page_bytes)}") or {}
        parts.append(page.get("content") or "")
        nxt = page.get("nextOffset")
        if not isinstance(nxt, int) or nxt <= offset:
            break
        offset = nxt
    return "".join(parts)
