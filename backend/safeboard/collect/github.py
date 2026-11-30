"""Read-only GitHub summary through the user's `gh` session."""
import datetime as dt
import json
import subprocess

from safeboard import config
from safeboard.collect.errors import SourceError
from safeboard.timeutil import ts


def gh(*args):
    r = subprocess.run(["gh", *args], capture_output=True, text=True, timeout=60)
    return json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else None


def checks(p):
    st = [c.get("conclusion") or c.get("state") or c.get("status") for c in p.get("statusCheckRollup") or []]
    if not st:
        return "yok"
    if any(s in ("FAILURE", "ERROR", "CANCELLED", "TIMED_OUT") for s in st):
        return "kırmızı"
    if all(s in ("SUCCESS", "SKIPPED", "NEUTRAL") for s in st):
        return "yeşil"
    return "sürüyor"


def repo_summary(repo, prs, run, now):
    open_prs = [p for p in prs if p["state"] == "OPEN"]
    cs = {}
    for p in open_prs:
        k = checks(p)
        cs[k] = cs.get(k, 0) + 1
    merged = [p for p in prs if p.get("mergedAt")]
    return {
        "repo": repo,
        "url": f"https://github.com/{repo}/pulls",
        "open": len(open_prs),
        "toMain": sum(1 for p in open_prs if p["baseRefName"] == "main"),
        "autoMerge": sum(1 for p in open_prs if any(l["name"] == "auto-merge" for l in p["labels"])),
        "checks": cs,
        "merged": len(merged),
        "merged24": sum(1 for p in merged if (now - ts(p["mergedAt"])).total_seconds() < 86400),
        "main": (run or [{}])[0].get("conclusion") or ((run or [{}])[0].get("status") or "bilinmiyor"),
        "latest": [{"n": p["number"], "title": p["title"], "at": p["mergedAt"], "url": f"https://github.com/{repo}/pull/{p['number']}"} for p in sorted(merged, key=lambda p: p["mergedAt"], reverse=True)[:5]],
    }


def github():
    now = dt.datetime.now(dt.timezone.utc)
    out = []
    for repo in config.REPOS:
        prs = gh("pr", "list", "-R", repo, "--state", "all", "--limit", "300", "--json", "number,title,state,createdAt,mergedAt,labels,baseRefName,statusCheckRollup") or []
        run = gh("run", "list", "-R", repo, "--branch", "main", "--limit", "1", "--json", "conclusion,status")
        out.append(repo_summary(repo, prs, run, now))
    return out


def gh_strict(*args):
    """Like `gh`, but an unreadable answer raises. A 404 answer returns None."""
    try:
        r = subprocess.run(["gh", *args], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as e:
        raise SourceError(f"gh çalışmadı: {type(e).__name__}")
    if r.returncode != 0:
        if "HTTP 404" in r.stderr:
            return None
        raise SourceError((r.stderr.strip().splitlines() or ["gh hata verdi"])[-1][:200])
    try:
        return json.loads(r.stdout) if r.stdout.strip() else None
    except ValueError:
        raise SourceError("gh yanıtı JSON değil")


class BlockerReader:
    """Read-only GitHub reader handed to `collect.blockers`."""

    def workflow_file(self, repo):
        return gh_strict("api", f"repos/{repo}/contents/.propr/workflow.yml?ref=main") is not None

    def app_installations(self, org):
        answer = gh_strict("api", f"orgs/{org}/installations?per_page=100")
        if answer is None:
            raise SourceError("HTTP 404")
        return answer.get("installations") or []

    def pull_requests(self, repo):
        prs = gh_strict("pr", "list", "-R", repo, "--state", "open", "--limit", "300", "--json", "number,state,mergeable,reviewDecision,baseRefName,statusCheckRollup,labels")
        if prs is None:
            raise SourceError("HTTP 404")
        return [dict(pr, repository=repo) for pr in prs]

    def label_events(self, repo, number):
        events = gh_strict("api", "--paginate", "--slurp", f"repos/{repo}/issues/{number}/events?per_page=100") or []
        return [
            {"label": (e.get("label") or {}).get("name"), "createdAt": e.get("created_at")}
            for page in events for e in page if e.get("event") == "labeled"
        ]

    def main_runs(self, repo):
        runs = gh_strict("run", "list", "-R", repo, "--branch", "main", "--limit", "20", "--json", "conclusion,status,createdAt")
        if runs is None:
            raise SourceError("HTTP 404")
        return runs
