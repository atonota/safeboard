"""Exercise the HTTP handler and Paperclip reader without network access."""

import io
import json
import unittest
from unittest.mock import Mock, patch
from urllib.error import URLError

from safeboard import config
from safeboard.web import server
from safeboard.web.cache import drop


class UmbrellaRunsApiTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(drop, "umbrella-runs")

    def request(self):
        handler = Mock()
        handler.path = "/api/umbrella-runs"
        server.H.do_GET(handler)
        status, body, content_type = handler.send.call_args.args
        self.assertEqual(content_type, "application/json")
        return status, json.loads(body)

    @patch("safeboard.collect.paperclip.urllib.request.urlopen")
    def test_response_uses_read_only_paperclip_data(self, urlopen):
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
            company + "/issues?limit=5000": [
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
                event("parent", "issue.checked_out", "status",
                      details={"status": "in_progress", "_previous": {"status": "todo"}}),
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
            return io.BytesIO(json.dumps(responses[path]).encode())

        urlopen.side_effect = paperclip_response
        self.assertEqual(self.request(), (200, {
            "firstRunAt": "2026-11-28T17:05:00+00:00",
            "lastRunAt": "2026-11-28T22:00:00+00:00",
            "items": [
                {"issueId": "parent", "identifier": "PARENT", "title": "Parent",
                 "ownerName": "Team B PO", "childCount": 1, "days": {"2026-11-28": 5},
                 "reasons": {"issue_blocker_stalled": 1}, "noReason": 4,
                 "groups": {"notFinished": 1, "newResult": 3, "commentOnly": 1},
                 "total": 5, "ratePercent": 60},
                {"issueId": "quiet", "identifier": "QUIET", "title": "Quiet",
                 "ownerName": "Team B PO", "childCount": 1, "days": {}, "reasons": {},
                 "noReason": 0, "groups": {"notFinished": 0, "newResult": 0, "commentOnly": 0},
                 "total": 0, "ratePercent": None},
            ],
        }))

    @patch("safeboard.web.cache.time.monotonic")
    @patch("safeboard.collect.paperclip.urllib.request.urlopen")
    def test_expired_result_is_not_served_when_paperclip_fails(self, urlopen, clock):
        clock.return_value = 100
        urlopen.side_effect = lambda *args, **kwargs: io.BytesIO(b"[]")
        self.assertEqual(self.request(), (200, {"items": [], "firstRunAt": None, "lastRunAt": None}))
        clock.return_value = 126
        urlopen.side_effect = URLError("private@example.invalid")
        self.assertEqual(self.request(), (502, {"error": "Paperclip verisi okunamadı."}))
