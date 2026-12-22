"""Tests for sorting "claude_auth_required" alarms into real and false (AJA-2395).

Every record here is fake. No test reads Paperclip and no test runs `claude`.
"""
import json
import os
import subprocess
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from safeboard.collect import paperclip as pc
from safeboard.flow import auth_alarm
from safeboard.web import server

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "auth_alarm"
SUCCESS_SIGTERM = (FIXTURES / "success_sigterm.log").read_text(encoding="utf-8")
NOT_LOGGED_IN = (FIXTURES / "not_logged_in.log").read_text(encoding="utf-8")
# What `claude auth status` might print. It must never reach the board data.
STATUS_SECRET = '{"loggedIn": true, "authMethod": "claude.ai", "email": "ornek@example.invalid", "orgId": "org-gizli"}'


def run(run_id, agent="agent-ornek-1", code="claude_auth_required", signal=None, finished="2026-11-27T21:09:51.300Z"):
    return {
        "id": run_id,
        "issueId": "issue-ornek",
        "agentId": agent,
        "status": "failed",
        "errorCode": code,
        "signal": signal,
        "createdAt": "2026-11-27T21:04:10.000Z",
        "startedAt": "2026-11-27T21:04:10.000Z",
        "finishedAt": finished,
    }


def agent(agent_id, folder):
    env = {} if folder is None else {"CLAUDE_CONFIG_DIR": folder}
    return {"id": agent_id, "name": agent_id.replace("agent-", "Ajan "), "adapterType": "claude_local", "adapterConfig": {"env": env}}


def completed(code=0, out="", err=""):
    return subprocess.CompletedProcess(["claude", "auth", "status"], code, out, err)


class FixtureTest(unittest.TestCase):
    """The two sample records of the acceptance criteria."""

    def test_success_with_sigterm_is_a_false_alarm(self):
        asked = []
        verdict, reason, session = auth_alarm.classify(SUCCESS_SIGTERM, lambda: asked.append(1) or auth_alarm.CLOSED)
        self.assertEqual((verdict, reason, session), (auth_alarm.FALSE, "success", None))
        self.assertIn("SIGTERM", SUCCESS_SIGTERM)
        self.assertEqual(asked, [], "a record with a success result needs no auth check")

    def test_not_logged_in_is_a_real_alarm(self):
        asked = []
        verdict, reason, session = auth_alarm.classify(NOT_LOGGED_IN, lambda: asked.append(1) or auth_alarm.CLOSED)
        self.assertEqual((verdict, reason, session), (auth_alarm.REAL, "authError", auth_alarm.CLOSED))
        self.assertEqual(asked, [1], "without a success result the board asks `claude auth status` once")

    def test_not_logged_in_stays_real_even_if_the_session_is_open_now(self):
        verdict, reason, _ = auth_alarm.classify(NOT_LOGGED_IN, lambda: auth_alarm.OPEN)
        self.assertEqual((verdict, reason), (auth_alarm.REAL, "authError"))


class SuccessTest(unittest.TestCase):
    def test_success_is_found_inside_paperclip_log_chunks(self):
        self.assertTrue(auth_alarm.has_success(SUCCESS_SIGTERM))
        self.assertFalse(auth_alarm.has_success(NOT_LOGGED_IN))

    def test_success_is_found_in_plain_stream_json(self):
        self.assertTrue(auth_alarm.has_success('{"type":"result","subtype":"success","is_error":false}'))

    def test_an_error_result_is_not_success(self):
        self.assertFalse(auth_alarm.has_success('{"type":"result","subtype":"success","is_error":true}'))
        self.assertFalse(auth_alarm.has_success('{"type":"result","subtype":"error_max_turns"}'))

    def test_the_word_success_in_text_is_not_a_result(self):
        self.assertFalse(auth_alarm.has_success('{"type":"assistant","message":"subtype success"}\nsuccess'))

    def test_empty_or_broken_record(self):
        self.assertFalse(auth_alarm.has_success(""))
        self.assertFalse(auth_alarm.has_success(None))
        self.assertFalse(auth_alarm.has_success("{not json\n[1,2]"))

    def test_record_text_uses_the_result_of_the_run_too(self):
        r = dict(run("run-r"), resultJson={"type": "result", "subtype": "success", "is_error": False})
        self.assertTrue(auth_alarm.has_success(auth_alarm.record_text(r, "")))

    def test_record_text_leaves_out_the_paperclip_error_message(self):
        r = dict(run("run-e"), error="Claude is not logged in. Please run /login")
        self.assertFalse(auth_alarm.has_auth_error(auth_alarm.record_text(r, SUCCESS_SIGTERM)))


class NoResultTest(unittest.TestCase):
    """A record with neither a success result nor an auth error text."""

    def test_open_session_means_a_false_alarm(self):
        self.assertEqual(auth_alarm.classify("killed", lambda: auth_alarm.OPEN), (auth_alarm.FALSE, "sessionOpen", auth_alarm.OPEN))

    def test_closed_session_means_a_real_alarm(self):
        self.assertEqual(auth_alarm.classify("killed", lambda: auth_alarm.CLOSED), (auth_alarm.REAL, "sessionClosed", auth_alarm.CLOSED))

    def test_unknown_account_folder_stays_a_real_alarm(self):
        self.assertEqual(auth_alarm.classify("killed", lambda: None), (auth_alarm.REAL, "noAccount", None))


class SessionStateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = self.tmp.name
        Path(self.folder, ".claude.json").write_text("{}", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def check(self, result=None, error=None):
        runner = mock.Mock(return_value=result, side_effect=error)
        return auth_alarm.session_state(self.folder, runner=runner), runner

    def test_command_runs_with_the_agent_account_folder(self):
        state, runner = self.check(completed(0, STATUS_SECRET))
        self.assertEqual(state, auth_alarm.OPEN)
        runner.assert_called_once()
        args, kwargs = runner.call_args
        self.assertEqual(args[0], ["claude", "auth", "status"])
        self.assertEqual(kwargs["env"]["CLAUDE_CONFIG_DIR"], self.folder)
        self.assertTrue(kwargs["capture_output"])
        self.assertIn("timeout", kwargs)

    def test_only_open_or_closed_comes_back(self):
        cases = [
            (completed(0, STATUS_SECRET), auth_alarm.OPEN),
            (completed(0, '{"loggedIn": false}'), auth_alarm.CLOSED),
            (completed(1, "", "Not logged in"), auth_alarm.CLOSED),
            (completed(0, "Not logged in. Run claude auth login."), auth_alarm.CLOSED),
            (completed(0, "Logged in using Claude account"), auth_alarm.OPEN),
        ]
        for result, want in cases:
            with self.subTest(out=result.stdout or result.stderr):
                state, _ = self.check(result)
                self.assertEqual(state, want)
                self.assertIn(state, ("açık", "kapalı"))

    def test_a_command_failure_counts_as_closed(self):
        for error in (FileNotFoundError("claude"), subprocess.TimeoutExpired("claude", 15), OSError("boom")):
            with self.subTest(error=type(error).__name__):
                state, _ = self.check(error=error)
                self.assertEqual(state, auth_alarm.CLOSED)

    def test_a_missing_folder_is_closed_and_the_command_is_not_run(self):
        runner = mock.Mock()
        self.assertEqual(auth_alarm.session_state(os.path.join(self.folder, "yok"), runner=runner), auth_alarm.CLOSED)
        runner.assert_not_called()
        self.assertFalse(os.path.exists(os.path.join(self.folder, "yok")))

    def test_account_folder_is_not_touched(self):
        before = {p.name: p.read_bytes() for p in Path(self.folder).iterdir()}
        self.check(completed(0, STATUS_SECRET))
        after = {p.name: p.read_bytes() for p in Path(self.folder).iterdir()}
        self.assertEqual(before, after)

    def test_process_environment_is_not_changed(self):
        old = os.environ.get("CLAUDE_CONFIG_DIR")
        self.check(completed(0, STATUS_SECRET))
        self.assertEqual(os.environ.get("CLAUDE_CONFIG_DIR"), old)


class AccountDirTest(unittest.TestCase):
    def test_plain_value(self):
        self.assertEqual(auth_alarm.account_dir(agent("agent-a", "/hesaplar/a")), "/hesaplar/a")

    def test_paperclip_env_binding(self):
        a = {"adapterConfig": {"env": {"CLAUDE_CONFIG_DIR": {"type": "plain", "value": "/hesaplar/b"}}}}
        self.assertEqual(auth_alarm.account_dir(a), "/hesaplar/b")

    def test_unknown(self):
        for a in (None, {}, {"adapterConfig": None}, agent("agent-c", None), {"adapterConfig": {"env": {"CLAUDE_CONFIG_DIR": "  "}}}):
            with self.subTest(agent=a):
                self.assertIsNone(auth_alarm.account_dir(a))


class SummarizeTest(unittest.TestCase):
    def setUp(self):
        self.logs = {"run-ok": SUCCESS_SIGTERM, "run-out": NOT_LOGGED_IN, "run-cut": "", "run-cut-2": ""}
        self.folders = {"agent-ornek-1": "/hesaplar/1", "agent-ornek-2": "/hesaplar/2"}
        self.checked = []

    def check(self, folder):
        self.checked.append(folder)
        return auth_alarm.CLOSED if folder == "/hesaplar/2" else auth_alarm.OPEN

    def summarize(self, runs):
        return auth_alarm.summarize(
            runs,
            log_of=lambda r: self.logs[r["id"]],
            folder_of=lambda r: self.folders.get(r["agentId"]),
            check=self.check,
            name_of=lambda r: r["agentId"].upper(),
        )

    def test_real_and_false_alarms_are_counted_apart(self):
        runs = [
            run("run-ok", "agent-ornek-1", signal="SIGTERM"),
            run("run-out", "agent-ornek-2"),
            run("run-cut", "agent-ornek-1", signal="SIGTERM"),
            run("run-other", code="issue_reassigned"),
        ]
        got = self.summarize(runs)
        self.assertEqual((got["real"], got["false"], got["runs"]), (1, 2, 4))
        self.assertEqual([(a["id"], a["verdict"], a["reason"], a["session"]) for a in got["alarms"]], [
            ("run-ok", "false", "success", None),
            ("run-out", "real", "authError", "kapalı"),
            ("run-cut", "false", "sessionOpen", "açık"),
        ])
        self.assertEqual(got["alarms"][0]["agent"], "AGENT-ORNEK-1")
        self.assertEqual(got["alarms"][0]["signal"], "SIGTERM")

    def test_each_account_folder_is_checked_once(self):
        self.summarize([run("run-cut", "agent-ornek-1"), run("run-cut-2", "agent-ornek-1"), run("run-ok", "agent-ornek-1")])
        self.assertEqual(self.checked, ["/hesaplar/1"])

    def test_agent_without_a_folder_is_not_checked(self):
        got = self.summarize([run("run-cut", "agent-yabanci")])
        self.assertEqual(self.checked, [])
        self.assertEqual((got["real"], got["alarms"][0]["reason"], got["alarms"][0]["session"]), (1, "noAccount", None))

    def test_list_is_limited_but_counts_are_not(self):
        self.logs.update({f"run-{i}": SUCCESS_SIGTERM for i in range(30)})
        got = self.summarize([run(f"run-{i}") for i in range(30)])
        self.assertEqual(got["false"], 30)
        self.assertEqual(len(got["alarms"]), auth_alarm.LIST_LIMIT)

    def test_no_runs(self):
        self.assertEqual(self.summarize([]), {"real": 0, "false": 0, "runs": 0, "alarms": []})


class ReaderTest(unittest.TestCase):
    def test_run_log_reads_every_page_from_a_read_endpoint(self):
        pages = [{"content": "a", "nextOffset": 1}, {"content": "b", "nextOffset": 2}, {"content": "c"}]
        with mock.patch.object(pc, "get", side_effect=pages) as get:
            self.assertEqual(pc.run_log("run a/1"), "abc")
        paths = [c.args[0] for c in get.call_args_list]
        self.assertTrue(all(p.startswith("/heartbeat-runs/run%20a%2F1/log?") for p in paths))
        self.assertIn("offset=0", paths[0])
        self.assertIn("offset=2", paths[2])

    def test_run_log_stops_at_the_page_limit(self):
        with mock.patch.object(pc, "get", side_effect=lambda p: {"content": "x", "nextOffset": int(p.split("offset=")[1].split("&")[0]) + 1}) as get:
            pc.run_log("run-b", max_pages=3)
        self.assertEqual(get.call_count, 3)


class ServerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.runs = [run("run-ok", "agent-ornek-1", signal="SIGTERM"), run("run-out", "agent-ornek-2")]
        self.agents = [agent("agent-ornek-1", self.tmp.name), agent("agent-ornek-2", self.tmp.name)]
        self.logs = {"run-ok": SUCCESS_SIGTERM, "run-out": NOT_LOGGED_IN}

    def tearDown(self):
        self.tmp.cleanup()

    def call(self, logs=None, status=None):
        status = status or completed(1, STATUS_SECRET.replace("true", "false"), "Not logged in")
        with mock.patch.object(pc, "heartbeat_runs", return_value=self.runs) as hr, \
                mock.patch.object(pc, "all_agents", return_value=self.agents), \
                mock.patch.object(pc, "run_log", side_effect=logs or self.logs.__getitem__), \
                mock.patch.object(auth_alarm.subprocess, "run", return_value=status) as sp:
            got = server.auth_alarms()
        hr.assert_called_once_with(server.config.RUN_LIMIT)
        return got, sp

    def test_endpoint_function_sorts_the_two_samples(self):
        got, sp = self.call()
        self.assertEqual((got["real"], got["false"]), (1, 1))
        self.assertEqual({a["id"]: a["verdict"] for a in got["alarms"]}, {"run-ok": "false", "run-out": "real"})
        self.assertEqual(sp.call_count, 1)
        self.assertEqual(sp.call_args.kwargs["env"]["CLAUDE_CONFIG_DIR"], self.tmp.name)
        self.assertEqual(got["alarms"][0]["agent"], "Ajan ornek-1")

    def test_status_output_never_reaches_the_board_data(self):
        got, _ = self.call(status=completed(0, STATUS_SECRET))
        text = json.dumps(got, ensure_ascii=False)
        for secret in ("ornek@example.invalid", "org-gizli", "claude.ai", "loggedIn", "authMethod"):
            self.assertNotIn(secret, text)
        self.assertEqual({a["session"] for a in got["alarms"]} - {None}, {"açık"})

    def test_a_missing_log_is_read_as_an_empty_record(self):
        gone = urllib.error.HTTPError("http://x", 404, "Not Found", None, None)

        def logs(run_id):
            if run_id == "run-out":
                raise gone
            return self.logs[run_id]

        got, _ = self.call(logs=logs, status=completed(0, STATUS_SECRET))
        self.assertEqual({a["id"]: a["reason"] for a in got["alarms"]}, {"run-ok": "success", "run-out": "sessionOpen"})

    def test_other_read_failures_are_not_hidden(self):
        with self.assertRaises(OSError):
            self.call(logs=mock.Mock(side_effect=OSError("down")))


if __name__ == "__main__":
    unittest.main()
