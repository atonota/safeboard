"""Blocker collector: human cards, ProPR signals and main branch CI (design section 7).

The readers are handed in. `collect.paperclip` and `collect.github` hold the real
ones. A collection starts three ways: the routine run, the "Yenile" button and the
page opening on localhost. No timer starts it.
"""
import datetime as dt
import re
import threading
from concurrent.futures import ThreadPoolExecutor

from safeboard import __version__
from safeboard.probe import ci, propr
from safeboard.timeutil import ts

MAX_CARD_REQUESTS = 4
TRIGGERS = ("routine", "refresh", "page_open")
CLOSED = {"done", "cancelled"}
MISSING = "eksik"
QUESTION_KIND = "ask_user_questions"


def _iso(moment):
    return moment.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")


def _utc_now():
    return dt.datetime.now(dt.timezone.utc)


def _ref(issue):
    return issue.get("identifier") or issue["id"]


def _natural(ref):
    m = re.fullmatch(r"(.*?)(\d+)", ref)
    return (m.group(1), int(m.group(2))) if m else (ref, 0)


class _Run:
    def __init__(self):
        self.missing = []
        self.warnings = []

    def read(self, source, fn, *args):
        """Return `(True, value)`. An unreadable source is marked and gives `(False, None)`."""
        try:
            return True, fn(*args)
        except Exception as e:  # one broken source must not stop the collection
            self.missing.append({"source": source, "status": MISSING, "error": str(e) or type(e).__name__})
            return False, None

    def warn(self, text):
        if text not in self.warnings:
            self.warnings.append(text)


def _card(card, issue):
    kind = card.get("kind") or card.get("type")
    opened = ts(card.get("createdAt"))
    return {
        "blocker_key": f"interaction:{card['id']}",
        "card_id": card["id"],
        "kind": kind,
        "root_cause_code": "gate.human_question" if kind == QUESTION_KIND else "gate.human_approval",
        "issue_id": _ref(issue),
        "issue_status": issue.get("status"),
        "opened_at": _iso(opened) if opened else None,
        "resolver_policy": card.get("resolverPolicy"),
        "addressee_user_id": card.get("addresseeUserId") or card.get("recipientUserId"),
        "addressee_agent_id": card.get("addresseeAgentId"),
    }


def _cards(run, paperclip, issues):
    """Read the cards of every open issue. At most four requests run together."""
    def one(issue):
        return issue, run.read(f"paperclip:interactions:{_ref(issue)}", paperclip.interactions, issue)

    with ThreadPoolExecutor(max_workers=MAX_CARD_REQUESTS) as pool:
        answers = list(pool.map(one, issues))
    cards, unread = [], []
    for issue, (ok, body) in answers:
        if not ok:
            unread.append(_ref(issue))
            continue
        for card in body or []:
            if (card.get("status") or card.get("state")) == "pending":
                cards.append(_card(card, issue))
    # pool.map keeps the issue order, but the missing list is filled by the threads.
    run.missing.sort(key=lambda m: _natural(m["source"]))
    return sorted(cards, key=lambda c: c["blocker_key"]), sorted(unread, key=_natural)


def _issues_by_pr(issues):
    out = {}
    for issue in issues:
        for product in issue.get("workProducts") or []:
            if product.get("type") in ("github_pr", "pull_request") and product.get("repository"):
                out.setdefault((product["repository"], product.get("number")), []).append(_ref(issue))
    return out


def _label_times(run, github, repo, prs):
    """Ask GitHub for the label time only where a ready pull request lacks it."""
    for pr in prs:
        if propr.is_ready(pr) and not pr.get("labelEvents"):
            ok, events = run.read(f"github:{repo}:label_events:{pr['number']}", github.label_events, repo, pr["number"])
            pr["labelEvents"] = events if ok else []


def _repo_roots(run, github, repo, conf, issues_by_pr, now, installations):
    roots = []
    _, workflow = run.read(f"github:{repo}:workflow", github.workflow_file, repo)
    _, prs = run.read(f"github:{repo}:pull_requests", github.pull_requests, repo)
    prs = [dict(pr) for pr in prs] if prs is not None else None
    if prs and conf.get("ready_pr_stall_minutes") is not None:
        _label_times(run, github, repo, prs)

    org = repo.split("/", 1)[0]
    if org not in installations:
        try:
            installations[org] = github.app_installations(org)
        except Exception:  # a personal account may not read this endpoint
            installations[org] = None
    state = propr.installation_state(installations[org], conf.get("propr_app_slug"))
    if state == "unknown":
        run.warn(propr.UNVERIFIED)

    root = propr.propr_root(repo, workflow, state, prs, conf.get("ready_pr_stall_minutes"), now)
    if root:
        linked = {ref for number in root["pull_requests"] for ref in issues_by_pr.get((repo, number), [])}
        root["issue_ids"] = sorted(linked, key=_natural)
        root["opened_at"] = _iso(root["opened_at"])
        for signal in root["signals"]:
            signal["started_at"] = _iso(signal["started_at"])
        roots.append(root)

    ok, runs = run.read(f"github:{repo}:main_ci", github.main_runs, repo)
    red = ci.main_ci_root(repo, runs) if ok else None
    if red:
        roots.append(red)
    return roots


def collect(paperclip, github, repos, conf, trigger, now=_utc_now):
    """Run one collection and return its `collect_run` record. Never raises for a bad source."""
    if trigger not in TRIGGERS:
        raise ValueError(f"Bilinmeyen tetikleyici: {trigger}")
    started = now()
    run = _Run()

    ok, listed = run.read("paperclip:issues", paperclip.issues)
    listed = listed if ok else []
    open_issues = [i for i in listed if i.get("status") not in CLOSED]
    cards, unread = _cards(run, paperclip, open_issues)

    if repos and conf.get("ready_pr_stall_minutes") is None:
        run.warn(propr.EMPTY_THRESHOLD)
    issues_by_pr = _issues_by_pr(open_issues)
    installations, common = {}, []
    for repo in repos:
        common += _repo_roots(run, github, repo, conf, issues_by_pr, started, installations)

    return {
        "collect_run_id": f"collect-{_iso(started)}-{trigger}",
        "trigger": trigger,
        "started_at": _iso(started),
        "finished_at": _iso(now()),
        "collector_version": __version__,
        "max_concurrency": MAX_CARD_REQUESTS,
        "issues_listed": len(listed),
        "open_issues": len(open_issues),
        "missing": run.missing,
        "data_incomplete": bool(run.missing),
        "warnings": run.warnings,
        "blockers": {"cards": cards, "unread_card_issues": unread, "common_roots": common},
    }


_busy = threading.Lock()
_worker = None


def start_once(trigger, job):
    """Start `job(trigger)` in the background unless a collection is already running."""
    global _worker
    if not _busy.acquire(blocking=False):
        return False

    def work():
        try:
            job(trigger)
        except Exception:  # the page keeps the previous record
            pass
        finally:
            _busy.release()

    _worker = threading.Thread(target=work, daemon=True)
    _worker.start()
    return True


def wait_idle(timeout=None):
    if _worker is not None:
        _worker.join(timeout)
