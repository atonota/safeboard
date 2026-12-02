"""Exercise the stopped-groups route and Paperclip reader offline."""

import io
import json
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.error import URLError
from urllib.request import Request

from safeboard import config
from safeboard.web import server
from safeboard.web.cache import drop

FIXTURES = Path(__file__).parent / "fixtures" / "stopped_groups"


def fixture(name):
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))


class StoppedGroupsApiTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(drop, "stopped-groups")

    def request(self):
        handler = Mock()
        handler.path = "/api/stopped-groups"
        server.H.do_GET(handler)
        status, body, content_type = handler.send.call_args.args
        self.assertEqual(content_type, "application/json")
        return status, json.loads(body)

    @patch("safeboard.collect.paperclip.urllib.request.urlopen")
    def test_groups_project_issues_from_read_only_paperclip_data(self, urlopen):
        ids = {f"issue-{i}" for i in range(101, 110)} | {"issue-601", "issue-602"}
        issues = [dict(issue, projectId=config.PROJECT, email="private@example.invalid")
                  for issue in fixture("issues") if issue["id"] in ids]
        for issue in issues:
            if issue["id"] == "issue-602":
                issue["projectId"] = "other-project"
        runs = [run for run in fixture("runs") if run["issueId"] in ids]
        for run in runs:
            run["contextSnapshot"] = {"issueId": run["issueId"]}
            run["error"] = "private@example.invalid fake-token"
            if run["issueId"] == "issue-101":
                run["contextSnapshot"] = None
            else:
                del run["issueId"]

        company = f"{config.API}/companies/{config.COMPANY}"
        responses = {
            company + "/issues?limit=5000": issues,
            company + "/heartbeat-runs?limit=1000&summary=true": runs,
        }

        def paperclip_response(request, *, timeout):
            request = Request(request) if isinstance(request, str) else request
            self.assertEqual(request.get_method(), "GET")
            return io.BytesIO(json.dumps(responses[request.full_url]).encode())

        urlopen.side_effect = paperclip_response
        expected = {case["no"]: case["records"] for case in fixture("expected")}
        singleton = next(record for record in expected[6]
                         if record["issues"][0]["identifier"] == "ORN-601")
        self.assertEqual(self.request(), (200, {
            "items": [singleton, *expected[1]],
            "firstRunAt": "2026-01-05T09:50:00+00:00",
            "lastRunAt": "2026-01-05T13:59:00+00:00",
        }))
        self.assertEqual(urlopen.call_count, 2)

    @patch("safeboard.web.cache.time.monotonic")
    @patch("safeboard.collect.paperclip.urllib.request.urlopen")
    def test_expired_result_is_not_served_when_paperclip_fails(self, urlopen, clock):
        clock.return_value = 100
        urlopen.side_effect = lambda *args, **kwargs: io.BytesIO(b"[]")
        self.assertEqual(self.request(), (200, {
            "items": [], "firstRunAt": None, "lastRunAt": None,
        }))
        clock.return_value = 126
        urlopen.side_effect = URLError("private@example.invalid fake-token")
        self.assertEqual(self.request(), (502, {"error": "Paperclip verisi okunamadı."}))

    @patch("safeboard.collect.paperclip.urllib.request.urlopen")
    def test_invalid_paperclip_payload_returns_safe_error(self, urlopen):
        for issues, runs in [
            ([], {"error": "private@example.invalid fake-token"}),
            ([], [None]),
            ([], [{"contextSnapshot": "invalid"}]),
            ([], None),
            ({"error": "private@example.invalid fake-token"}, []),
            ([None], []),
        ]:
            with self.subTest(issues=issues, runs=runs):
                urlopen.side_effect = [io.BytesIO(json.dumps(data).encode())
                                       for data in (issues, runs)]
                self.assertEqual(self.request(), (502, {"error": "Paperclip verisi okunamadı."}))

    def test_umbrella_runs_route_is_not_part_of_this_change(self):
        # The umbrella-runs endpoint belongs to PR #16. This branch only adds stopped groups.
        handler = Mock()
        handler.path = "/api/umbrella-runs"
        server.H.do_GET(handler)
        self.assertEqual(handler.send.call_args.args[0], 404)
        self.assertFalse(hasattr(server, "umbrella_runs"))
