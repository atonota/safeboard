"""Exercise the HTTP handler and Paperclip reader without network access."""

import io
import json
import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from time import monotonic, sleep
from unittest.mock import Mock, patch
from urllib.error import URLError

from safeboard import config
from safeboard.collect import paperclip
from safeboard.web import server
from safeboard.web.cache import drop


def wait_for_duplicate(calculate, timeout):
    deadline = monotonic() + timeout
    while calculate.call_count == 1 and monotonic() < deadline:
        sleep(0.005)
    return calculate.call_count > 1


def paperclip_page(items, *, next_id=None):
    response = io.BytesIO(json.dumps(items).encode())
    response.headers = {"X-Paperclip-Has-More": "true" if next_id else "false"}
    if next_id:
        response.headers["X-Paperclip-Next-After-Id"] = next_id
    return response


class UmbrellaRunsApiTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(drop, "umbrella-runs")

    def request(self, path="/api/umbrella-runs"):
        handler = Mock()
        handler.path = path
        server.H.do_GET(handler)
        status, body, content_type = handler.send.call_args.args
        self.assertEqual(content_type, "application/json")
        return status, json.loads(body)

    @patch("safeboard.web.cache.time.monotonic", return_value=100)
    @patch("safeboard.collect.paperclip.urllib.request.urlopen")
    def test_response_uses_read_only_paperclip_data(self, urlopen, clock):
        def issue(id_, parent=None):
            return {
                "id": id_, "parentId": parent, "projectId": config.PROJECT,
                "identifier": id_.upper(), "title": id_.title(),
                "assigneeAgentId": "agent",
            }

        def run(id_, issue_id, status, created, started=None, reason=None):
            return {
                "id": id_, "status": status, "createdAt": created, "startedAt": started,
                "contextSnapshot": {"issueId": issue_id, "wakeReason": reason},
            }

        def event(issue_id, action, run_id, **fields):
            return {
                "entityType": "issue", "entityId": issue_id,
                "action": action, "runId": run_id, **fields,
            }

        company = f"/companies/{config.COMPANY}"
        responses = {
            company + "/issues?limit=1000&sortField=id&sortDir=asc": [
                issue("quiet"), issue("quiet-child", "quiet"),
                issue("parent"), issue("child", "parent"), issue("leaf"),
            ],
            company + "/agents": [{"id": "agent", "name": "Team B PO", "email": "private@example.invalid"}],
            company + "/heartbeat-runs?limit=1000&summary=true": [
                run("waiting", "parent", "queued", "2026-11-28T22:00:00Z"),
                run("child-run", "child", "succeeded", "2026-11-28T21:30:00Z"),
                run("failure", "parent", "failed", "2026-11-28T21:00:00Z"),
                run("document", "parent", "succeeded", "2026-11-28T20:00:00Z"),
                run("comment", "parent", "succeeded", "2026-11-28T19:00:00Z"),
                run("status", "parent", "succeeded", "2026-11-28T18:00:00Z"),
                run("creation", "parent", "succeeded", "2026-11-28T17:00:00Z",
                    "2026-11-28T20:05:00+03:00", "issue_blocker_stalled"),
            ],
            "/issues/parent/activity": [
                event("parent", "issue.document_updated", "document"),
                event("parent", "issue.document_created", "failure"),
                event("parent", "issue.comment_added", "comment"),
                event("parent", "issue.updated", "status",
                      createdAt="2026-11-28T18:01:00Z",
                      details={"status": "done", "_previous": {"status": "todo"}}),
                event("parent", "issue.released", "comment",
                      details={"status": "in_progress", "_previous": {"status": "in_progress"}}),
                event("parent", "issue.document_created", None),
            ],
            "/issues/child/activity": [event("child", "issue.created", "creation")],
        }

        def paperclip_response(request, *, timeout):
            if isinstance(request, str):
                url = request
            else:
                self.assertEqual(request.get_method(), "GET")
                url = request.full_url
            path = url.removeprefix(config.API)
            return paperclip_page(responses[path])

        urlopen.side_effect = paperclip_response
        self.assertEqual(self.request(), (200, {
            "issuesComplete": True, "missingPriorStatusCount": 2,
            "firstRunAt": "2026-11-28T17:05:00+00:00",
            "lastRunAt": "2026-11-28T22:00:00+00:00",
            "items": [
                {"issueId": "parent", "identifier": "PARENT", "title": "Parent",
                 "ownerName": "Team B PO", "childCount": 1, "days": {"2026-11-28": 5},
                 "reasons": {"issue_blocker_stalled": 1}, "noReason": 4,
                 "groups": {"notFinished": 1, "newResult": 2, "commentOnly": 2},
                 "missingPriorStatusCount": 2,
                 "total": 5, "ratePercent": 40},
                {"issueId": "quiet", "identifier": "QUIET", "title": "Quiet",
                 "ownerName": "Team B PO", "childCount": 1, "days": {}, "reasons": {},
                 "noReason": 0, "groups": {"notFinished": 0, "newResult": 0, "commentOnly": 0},
                 "total": 0, "ratePercent": None, "missingPriorStatusCount": 0},
            ],
        }))

        first_requests = urlopen.call_count
        clock.return_value += 30
        status, body = self.request()
        self.assertEqual(status, 200)
        self.assertEqual(len(body["items"]), 2)
        refresh = urlopen.call_args_list[first_requests:]
        self.assertEqual(len(refresh), first_requests - 2)
        self.assertFalse(any("/activity" in str(call.args[0]) for call in refresh))

        clock.return_value += 30
        responses[company + "/heartbeat-runs?limit=1000&summary=true"].append(
            run("new", "parent", "succeeded", "2026-11-28T23:00:00Z")
        )
        responses["/issues/parent/activity"].append(
            event("parent", "issue.document_updated", "new")
        )
        status, body = self.request()
        self.assertEqual(status, 200)
        self.assertEqual(body["items"][0]["groups"]["newResult"], 3)

    @patch("safeboard.web.cache.time.monotonic", return_value=100)
    @patch("safeboard.collect.paperclip.urllib.request.urlopen")
    def test_activity_reads_do_not_grow_with_existing_children(self, urlopen, clock):
        company = f"/companies/{config.COMPANY}"
        issues = []
        runs = []
        activity = {"parent": []}
        reads = []

        def add_issue(issue_id, parent=None, run_id=None):
            issues.append({"id": issue_id, "parentId": parent, "projectId": config.PROJECT,
                           "identifier": issue_id, "title": issue_id})
            if parent:
                activity[issue_id] = [
                    {"entityType": "issue", "entityId": issue_id, "action": "issue.created",
                     "runId": run_id},
                ]

        def add_run(number, issue_id="parent"):
            run_id = f"run-{number}"
            runs.append({"id": run_id, "status": "succeeded", "createdAt": "2026-11-28T17:00:00Z",
                         "contextSnapshot": {"issueId": issue_id}})
            return run_id

        add_issue("parent")
        for number in range(665):
            add_run(number)
        for number in range(700):
            add_issue(f"child-{number}", "parent", f"run-{number}" if number < 118 else None)

        def respond(request, *, timeout):
            if isinstance(request, str):
                url = request
            else:
                self.assertEqual(request.get_method(), "GET")
                url = request.full_url
            path = url.removeprefix(config.API)
            if path.startswith(company + "/issues?"):
                return paperclip_page(issues)
            if path.startswith(company + "/heartbeat-runs?"):
                return paperclip_page(runs)
            if path == company + "/agents":
                return paperclip_page([])
            prefix, issue_id, suffix = path.strip("/").split("/")
            self.assertEqual((prefix, suffix), ("issues", "activity"))
            reads.append(issue_id)
            return paperclip_page(activity[issue_id])

        urlopen.side_effect = respond

        def refresh(elapsed, total, new_results, expected_reads):
            clock.return_value += elapsed
            reads.clear()
            status, body = self.request()
            self.assertEqual(status, 200)
            item = next(item for item in body["items"] if item["issueId"] == "parent")
            self.assertEqual(item["total"], total)
            self.assertEqual(item["groups"]["newResult"], new_results)
            self.assertEqual(item["ratePercent"], 18)
            with self.subTest(elapsed=elapsed, total=total):
                self.assertEqual(len(reads), len(expected_reads))
                self.assertCountEqual(reads, expected_reads)

        refresh(0, 665, 118, activity.keys())
        refresh(30, 665, 118, ())
        refresh(301, 665, 118, ())
        late_run = add_run(665)
        add_issue("late-child", "parent", late_run)
        late_activity = activity["late-child"]
        activity["late-child"] = []
        refresh(30, 666, 118, ("parent", "late-child"))

        activity["late-child"] = late_activity
        refresh(275, 666, 118, ())
        refresh(25, 666, 119, ("late-child",))
        refresh(301, 666, 119, ())

        nested_run = add_run(666)
        add_issue("nested-child", "parent", nested_run)
        nested_creation, = activity["nested-child"]
        own_run = add_run(667, "nested-child")
        add_issue("grandchild", "nested-child", own_run)
        activity["nested-child"] = [
            {"entityType": "issue", "entityId": "nested-child", "action": "issue.document_updated",
             "runId": own_run},
        ]
        refresh(30, 667, 119, ("parent", "nested-child", "grandchild"))

        activity["nested-child"].append(nested_creation)
        refresh(275, 667, 119, ())
        refresh(25, 667, 120, ("nested-child",))
        refresh(301, 667, 120, ())

    @patch("safeboard.collect.paperclip.urllib.request.urlopen")
    def test_issue_pages_and_partial_read(self, urlopen):
        base = f"{config.API}/companies/{config.COMPANY}/issues?limit=1000&sortField=id&sortDir=asc"

        def issue(id_, parent=None):
            return {"id": id_, "parentId": parent, "projectId": config.PROJECT,
                    "title": id_, "identifier": id_}

        first = [issue(f"filler-{i:04d}") for i in range(998)]
        first += [issue("parent-a"), issue("parent-b")]

        def respond(url, *, timeout):
            if url == base:
                return paperclip_page(first, next_id="parent-b")
            if url == base + "&afterId=parent-b":
                if incomplete:
                    raise URLError("page unavailable")
                return paperclip_page([issue("zz-child-a", "parent-a"),
                                       issue("zz-child-b", "parent-b")])
            if url.startswith(base):
                self.fail(f"unexpected issue page: {url}")
            if url.endswith("/agents") or "/heartbeat-runs?" in url:
                return paperclip_page([])
            self.fail(f"unexpected Paperclip request: {url}")

        urlopen.side_effect = respond
        for incomplete in (False, True):
            with self.subTest(incomplete=incomplete):
                drop("umbrella-runs")
                status, result = self.request()
                self.assertEqual(status, 200)
                self.assertIs(result["issuesComplete"], not incomplete)
                self.assertEqual([item["issueId"] for item in result["items"]],
                                 [] if incomplete else ["parent-a", "parent-b"])
                if incomplete:
                    with self.assertRaisesRegex(ValueError, "issue list is incomplete"):
                        paperclip.all_issues()
                else:
                    self.assertEqual(len(paperclip.all_issues()), 1002)

    @patch("safeboard.web.server.gh_reader.github", return_value={})
    @patch("safeboard.web.server.sprint.sprint_conf")
    @patch("safeboard.collect.paperclip.urllib.request.urlopen")
    def test_shared_issue_reader_feeds_board_and_burndown(self, urlopen, sprint_conf, github):
        for prefix in ("pc", "gh", "bd:", "raw:", "runs"):
            self.addCleanup(drop, prefix)

        sprint_conf.return_value = {"name": "Test", "start": "2020-01-02", "end": "2020-01-03"}
        first = {"id": "a", "identifier": "A", "status": "todo",
                 "projectId": config.PROJECT, "createdAt": "2020-01-01T01:00:00Z"}
        second = dict(first, id="b", identifier="B")

        def respond(url, *, timeout):
            if "/issues?" in url:
                if "&afterId=a" in url:
                    return paperclip_page([second])
                return paperclip_page([first], next_id="a")
            if "/heartbeat-runs?" in url:
                return paperclip_page([])
            self.assertTrue(url.endswith("/agents"))
            return paperclip_page([])

        urlopen.side_effect = respond
        status, board = self.request("/api/data")
        self.assertEqual(status, 200)
        self.assertEqual(board["errors"], [])
        self.assertEqual(board["paperclip"]["status"], {"todo": 2})
        status, burndown = self.request("/api/burndown")
        self.assertEqual(status, 200)
        self.assertEqual(burndown["committed"], 2)

    @patch("safeboard.web.server.umbrella_runs")
    def test_concurrent_requests_calculate_once(self, calculate):
        for fails in (False, True):
            with self.subTest(fails=fails):
                drop("umbrella-runs")
                calculate.reset_mock()
                self.assert_concurrent_requests(calculate, fails)

    def assert_concurrent_requests(self, calculate, fails):
        entered = Event()
        release = Event()
        second_started = Event()

        def calculate_once():
            entered.set()
            if not release.wait(3):
                raise AssertionError("calculation was not released")
            if fails:
                raise URLError("upstream unavailable")
            return {}

        def second_request():
            second_started.set()
            return self.request()

        calculate.side_effect = calculate_once
        with ThreadPoolExecutor(2) as pool:
            first = pool.submit(self.request)
            try:
                self.assertTrue(entered.wait(1))
                second = pool.submit(second_request)
                self.assertTrue(second_started.wait(1))
                # A concurrent calculation would enter before the first one finishes.
                self.assertFalse(wait_for_duplicate(calculate, 0.1))
            finally:
                release.set()
            result = first.result(timeout=1)
            self.assertEqual(result, second.result(timeout=1))
            self.assertEqual(result[0], 502 if fails else 200)
        calculate.assert_called_once_with()

    @patch("safeboard.web.cache.time.monotonic")
    @patch("safeboard.collect.paperclip.urllib.request.urlopen")
    def test_expired_result_is_not_served_when_paperclip_fails(self, urlopen, clock):
        clock.return_value = 100
        urlopen.side_effect = lambda *args, **kwargs: paperclip_page([])
        self.assertEqual(self.request(), (200, {"items": [], "firstRunAt": None, "lastRunAt": None,
                                                     "issuesComplete": True, "missingPriorStatusCount": 0}))
        clock.return_value = 126
        urlopen.side_effect = URLError("private@example.invalid")
        self.assertEqual(self.request(), (502, {"error": "Paperclip verisi okunamadı."}))
