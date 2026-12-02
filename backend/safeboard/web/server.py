"""HTTP server: serves the built page and the JSON API on 127.0.0.1."""
import datetime as dt
import json
import os
import re
import threading
import urllib.error
from collections import Counter, defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from safeboard import config
from safeboard.collect import github as gh_reader
from safeboard.collect import paperclip as pc
from safeboard.flow.board import summary
from safeboard.flow.burndown import burndown as burndown_calc
from safeboard.flow.reassign import counts as reassign_counts
from safeboard.pi import sprint
from safeboard.timeutil import ts
from safeboard.umbrella_runs import ACTIVITY_ACTIONS, calculate_umbrella_runs
from safeboard.web.cache import cached, drop

LOCAL = dt.datetime.now().astimezone().tzinfo
_ACTIVITY_TTL = float("inf")
_MISSING_CREATION_TTL_SECONDS = 5 * 60
_ACTIVITY_PREFIX = "umbrella-runs:activity:"


def machine():
    la = os.getloadavg()
    return {"load": round(la[0]), "cpus": os.cpu_count()}


def paperclip():
    issues = pc.project_issues(pc.all_issues())
    agents = {a["id"]: a for a in pc.all_agents()}
    return summary(issues, agents, dt.datetime.now(dt.timezone.utc))


def reassign():
    """Counts of "issue_reassigned" cancellations in the recent runs, in three groups."""
    def activity_of(issue_id):
        try:
            return pc.issue_activity(issue_id)
        except urllib.error.HTTPError as e:
            if e.code == 404:  # the issue is gone; the run is counted with an unknown reassigner
                return None
            raise

    return reassign_counts(pc.heartbeat_runs(config.RUN_LIMIT), activity_of)


def burndown(team="Hepsi"):
    issues = pc.project_issues(cached("raw:issues", 20, pc.all_issues))
    agents = {a["id"]: a["name"] for a in cached("raw:agents", 60, pc.all_agents)}
    return burndown_calc(issues, agents, sprint.sprint_conf(), team, dt.datetime.now(LOCAL).date(), LOCAL)


def _umbrella_activity(issue_id, actions):
    return [
        event for event in pc.issue_activity(issue_id)
        if event["entityType"] == "issue" and event["action"] in actions
    ]


def _child_creation_ttl(events):
    if any(event["action"] == "issue.created" for event in events):
        return _ACTIVITY_TTL
    return _MISSING_CREATION_TTL_SECONDS


def umbrella_runs():
    issues, issues_complete = pc.read_all_issues()
    project = {issue["id"]: issue for issue in pc.project_issues(issues)}
    children = Counter(issue.get("parentId") for issue in issues)
    agents = {agent["id"]: agent["name"] for agent in pc.all_agents()}
    runs = pc.recent_runs()
    successful_runs = defaultdict(set)
    for run in runs:
        issue_id = run["issueId"]
        if run["status"] == "succeeded" and issue_id in project and children[issue_id]:
            successful_runs[issue_id].add(run["id"])

    activity = []
    for issue in issues:
        issue_id = issue["id"]
        own_runs = successful_runs.get(issue_id)
        parent_has_runs = issue.get("parentId") in successful_runs
        if own_runs:
            # Only an umbrella's own successful runs can change its calculation history.
            events = cached(
                f"{_ACTIVITY_PREFIX}{issue_id}",
                _child_creation_ttl if parent_has_runs else _ACTIVITY_TTL,
                lambda: _umbrella_activity(issue_id, ACTIVITY_ACTIONS),
                allow_stale=False, version=frozenset(own_runs),
            )
        elif parent_has_runs:
            # A creation event is immutable once it becomes visible.
            events = cached(
                f"{_ACTIVITY_PREFIX}{issue_id}", _child_creation_ttl,
                lambda: _umbrella_activity(issue_id, {"issue.created"}), allow_stale=False,
            )
        else:
            continue
        activity.extend(events)
    relevant_issues = [
        issue for issue in issues if issue["id"] in project or issue.get("parentId") in project
    ]
    items = []
    for item in calculate_umbrella_runs(relevant_issues, runs, activity):
        issue_id = item["issueId"]
        if issue_id in project:
            issue = project[issue_id]
            item.update(title=issue["title"], ownerName=agents.get(issue.get("assigneeAgentId")),
                        childCount=children[issue_id])
            items.append(item)
    items.sort(key=lambda item: -item["total"])
    times = [ts(run.get("startedAt") or run["createdAt"]).astimezone(dt.timezone.utc) for run in runs]
    return {
        "items": items,
        "issuesComplete": issues_complete,
        "missingPriorStatusCount": sum(item["missingPriorStatusCount"] for item in items),
        "firstRunAt": min(times).isoformat() if times else None,
        "lastRunAt": max(times).isoformat() if times else None,
    }


STATIC = {
    "/font.woff2": ("font.woff2", "font/woff2"),
    # PWA files: home screen manifest, icons and the service worker.
    "/manifest.webmanifest": ("manifest.webmanifest", "application/manifest+json"),
    "/sw.js": ("sw.js", "text/javascript; charset=utf-8"),
    "/icons/icon-192.png": ("icons/icon-192.png", "image/png"),
    "/icons/icon-512.png": ("icons/icon-512.png", "image/png"),
    "/icons/icon-maskable-512.png": ("icons/icon-maskable-512.png", "image/png"),
    "/icons/apple-touch-icon.png": ("icons/apple-touch-icon.png", "image/png"),
}
ASSET_PATH = re.compile(r"/assets/[A-Za-z0-9_-]+\.(js|css)")
ASSET_TYPES = {"js": "text/javascript; charset=utf-8", "css": "text/css; charset=utf-8"}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def file(self, name, ctype, *, is_asset=False):
        try:
            with open(config.STATIC_DIR / name, "rb") as f:
                return self.send(200, f.read(), ctype)
        except FileNotFoundError:
            if is_asset and (config.STATIC_DIR / "index.html").is_file():
                return self.send(404, b"not found", "text/plain")
            return self.send(503, "Arayüz derlenmemiş. frontend klasöründe npm run build çalıştırın.".encode(), "text/plain; charset=utf-8")

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            return self.file("index.html", "text/html; charset=utf-8")
        if self.path in STATIC:
            return self.file(*STATIC[self.path])
        asset = ASSET_PATH.fullmatch(urlparse(self.path).path)
        if asset:
            return self.file(asset.group(0)[1:], ASSET_TYPES[asset.group(1)], is_asset=True)
        if self.path == "/api/data":
            data = {"at": dt.datetime.now(dt.timezone.utc).isoformat(), "machine": machine()}
            errors = []
            try:
                data["paperclip"] = cached("pc", 25, paperclip)
            except Exception as e:  # report the failure on the page instead of a blank board
                errors.append(f"Paperclip okunamadı: {e}")
            try:
                data["reassign"] = cached("runs", 120, reassign)
            except Exception as e:
                errors.append(f"Çalışma kayıtları okunamadı: {e}")
            try:
                data["github"] = cached("gh", 90, gh_reader.github)
            except Exception as e:
                errors.append(f"GitHub okunamadı: {e}")
            data["errors"] = errors
            return self.send(200, json.dumps(data, ensure_ascii=False).encode(), "application/json")
        if self.path.startswith("/api/burndown"):
            team = parse_qs(urlparse(self.path).query).get("team", ["Hepsi"])[0]
            try:
                data = cached("bd:" + team, 25, lambda: burndown(team))
            except Exception as e:
                data = {"error": f"Burndown hesaplanamadı: {e}"}
            return self.send(200, json.dumps(data, ensure_ascii=False).encode(), "application/json")
        if urlparse(self.path).path == "/api/umbrella-runs":
            try:
                data = cached("umbrella-runs", 25, umbrella_runs, allow_stale=False)
            except (OSError, ValueError, KeyError, TypeError):
                data = {"error": "Paperclip verisi okunamadı."}
                return self.send(502, json.dumps(data, ensure_ascii=False).encode(), "application/json")
            return self.send(200, json.dumps(data, ensure_ascii=False).encode(), "application/json")
        self.send(404, b"not found", "text/plain")

    def do_PUT(self):
        if self.path != "/api/sprint" or self.headers.get("Origin") not in (None, f"http://127.0.0.1:{config.PORT}"):
            return self.send(403, b"forbidden", "text/plain")
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0")) or 0))
            conf = sprint.parse(body)
        except Exception as e:
            return self.send(400, json.dumps({"error": str(e)}, ensure_ascii=False).encode(), "application/json")
        sprint.save(conf)
        drop("bd:")
        self.send(200, json.dumps(conf, ensure_ascii=False).encode(), "application/json")


def warm():
    for key, ttl, fn in (("pc", 25, paperclip), ("runs", 120, reassign), ("gh", 90, gh_reader.github), ("bd:Hepsi", 25, lambda: burndown("Hepsi"))):
        threading.Thread(target=lambda k=key, t=ttl, f=fn: cached(k, t, f), daemon=True).start()


def main():
    warm()
    ThreadingHTTPServer(("127.0.0.1", config.PORT), H).serve_forever()


if __name__ == "__main__":
    main()
