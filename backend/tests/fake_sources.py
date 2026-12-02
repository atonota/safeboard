"""Fake Paperclip and fake GitHub readers built from the blocker fixtures.

The fakes answer from JSON files. They never open a socket and never start a process.
"""
import json
import threading
import time
from pathlib import Path

from safeboard.collect.errors import SourceError

FIXTURES = Path(__file__).parent / "fixtures" / "blockers"


def load(scenario, name):
    return json.loads((FIXTURES / scenario / f"{name}.json").read_text(encoding="utf-8"))


class FakePaperclip:
    """Answers the issue list and the per-issue card list. Counts parallel card requests."""

    def __init__(self, data, delay=0.0, issues_error=None):
        self.data = data
        self.delay = delay
        self.issues_error = issues_error
        self.requested = []
        self.in_flight = 0
        self.peak = 0
        self._lock = threading.Lock()

    def issues(self):
        if self.issues_error:
            raise SourceError(self.issues_error)
        return self.data["issues"]

    def interactions(self, issue):
        with self._lock:
            self.requested.append(issue["id"])
            self.in_flight += 1
            self.peak = max(self.peak, self.in_flight)
        try:
            if self.delay:
                time.sleep(self.delay)
            answer = self.data["interactions"].get(issue["id"], {"status": 200, "body": []})
            if answer["status"] != 200:
                raise SourceError(f"HTTP {answer['status']}")
            return answer["body"]
        finally:
            with self._lock:
                self.in_flight -= 1


class FakeGitHub:
    """Answers the three ProPR signals and the main branch runs from fixture data."""

    def __init__(self, data, installations=None, main_runs=None, broken=()):
        self.data = data
        self.installations = installations
        self.runs = main_runs or {}
        self.broken = set(broken)
        self.label_event_calls = []

    def repos(self):
        return sorted({pr["repository"] for pr in self.data["pullRequests"]} | set(self.runs))

    def _fail(self, what, repo):
        if (what, repo) in self.broken:
            raise SourceError("HTTP 502")

    def workflow_file(self, repo):
        self._fail("workflow", repo)
        answer = self.data["contents"].get(f"{repo}/contents/.propr/workflow.yml?ref=main")
        if answer is None:
            return True
        if answer["status"] == 404:
            return False
        if answer["status"] != 200:
            raise SourceError(f"HTTP {answer['status']}")
        return True

    def app_installations(self, org):
        if self.installations is None:
            raise SourceError("HTTP 403")
        return self.installations

    def pull_requests(self, repo):
        self._fail("prs", repo)
        return [pr for pr in self.data["pullRequests"] if pr["repository"] == repo]

    def label_events(self, repo, number):
        self.label_event_calls.append((repo, number))
        return []

    def main_runs(self, repo):
        self._fail("runs", repo)
        return self.runs.get(repo, [])
