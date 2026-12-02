"""Blocker collector: human cards, ProPR signals and main branch CI (design section 7)."""
import datetime as dt
import json
import re
import tempfile
import unittest
from pathlib import Path

from safeboard.collect import blockers, runs
from safeboard.probe import ci, propr, settings

from tests.fake_sources import FakeGitHub, FakePaperclip, load

NOW = dt.datetime(2026, 11, 28, 12, 0, tzinfo=dt.timezone.utc)
BACKEND = Path(__file__).resolve().parents[1]
# The fake threshold differs from the RTE value on purpose. It proves the code reads the setting.
FAKE_SETTINGS = {"ready_pr_stall_minutes": 45, "propr_app_slug": "ornek-propr"}


def collect(scenario, conf=FAKE_SETTINGS, paperclip=None, github=None, **kwargs):
    paperclip = paperclip or FakePaperclip(load(scenario, "paperclip"))
    github = github or FakeGitHub(load(scenario, "github"))
    record = blockers.collect(
        paperclip, github, github.repos(), conf, trigger="routine", now=lambda: NOW, **kwargs
    )
    return record, paperclip, github


def roots(record, prefix):
    return [r for r in record["blockers"]["common_roots"] if r["blocker_key"].startswith(prefix)]


class HumanCards(unittest.TestCase):
    def test_missed_repo_decision_card_is_its_own_root(self):
        record, _, _ = collect("s2-propr")
        cards = {c["blocker_key"]: c for c in record["blockers"]["cards"]}
        card = cards["interaction:card-2026"]
        self.assertEqual(card["issue_id"], "FIX-2026")
        self.assertEqual(card["issue_status"], "blocked")
        self.assertEqual(card["root_cause_code"], "gate.human_question")
        self.assertEqual(card["opened_at"], "2026-11-27T09:00:00Z")
        self.assertEqual(card["resolver_policy"], "human_only")
        self.assertIsNone(card["addressee_user_id"])

    def test_confirmation_card_gets_the_approval_code(self):
        record, _, _ = collect("s2-propr")
        cards = {c["blocker_key"]: c for c in record["blockers"]["cards"]}
        self.assertEqual(set(cards), {"interaction:card-2026", "interaction:card-1978"})
        self.assertEqual(cards["interaction:card-1978"]["root_cause_code"], "gate.human_approval")
        self.assertEqual(cards["interaction:card-1978"]["addressee_user_id"], "user-musteri")

    def test_only_open_issues_are_scanned(self):
        source = load("s2-propr", "paperclip")
        record, paperclip, _ = collect("s2-propr")
        open_ids = {i["id"] for i in source["issues"] if i["status"] not in ("done", "cancelled")}
        self.assertEqual(set(paperclip.requested), open_ids)
        self.assertNotIn("FIX-2057", paperclip.requested)
        self.assertEqual(record["issues_listed"], len(source["issues"]))
        self.assertEqual(record["open_issues"], len(open_ids))

    def test_backlog_issue_is_open(self):
        _, paperclip, _ = collect("s1-temel")
        self.assertIn("FIX-131", paperclip.requested)

    def test_real_paperclip_field_names_are_read(self):
        data = {
            "issues": [{"id": "uuid-1", "identifier": "FIX-9", "status": "in_review"}],
            "interactions": {"uuid-1": {"status": 200, "body": [
                {"id": "c1", "kind": "ask_user_questions", "status": "pending",
                 "resolverPolicy": "human_only", "addresseeUserId": "user-musteri",
                 "createdAt": "2026-11-27T19:33:45.545Z"},
                {"id": "c2", "kind": "ask_user_questions", "status": "answered",
                 "resolverPolicy": "human_only", "createdAt": "2026-11-27T10:00:00Z"},
            ]}},
        }
        record, _, _ = collect(None, paperclip=FakePaperclip(data), github=FakeGitHub({"pullRequests": [], "contents": {}}))
        self.assertEqual([c["blocker_key"] for c in record["blockers"]["cards"]], ["interaction:c1"])
        card = record["blockers"]["cards"][0]
        self.assertEqual((card["issue_id"], card["addressee_user_id"]), ("FIX-9", "user-musteri"))
        self.assertEqual(card["opened_at"], "2026-11-27T19:33:45.545000Z")

    def test_at_most_four_card_requests_run_together(self):
        paperclip = FakePaperclip(load("s3-satir-siniri", "paperclip"), delay=0.005)
        record, _, _ = collect("s3-satir-siniri", paperclip=paperclip)
        self.assertEqual(len(paperclip.requested), 84)
        self.assertGreater(paperclip.peak, 1)
        self.assertLessEqual(paperclip.peak, 4)
        self.assertEqual(record["max_concurrency"], 4)
        self.assertEqual(blockers.MAX_CARD_REQUESTS, 4)


class UnreadableSources(unittest.TestCase):
    def test_unreadable_card_is_marked_missing_and_collection_finishes(self):
        record, paperclip, _ = collect("s4-okunamayan-kaynak")
        self.assertEqual(record["missing"], [
            {"source": "paperclip:interactions:FIX-121", "status": "eksik", "error": "HTTP 500"}
        ])
        self.assertTrue(record["data_incomplete"])
        self.assertEqual(record["blockers"]["unread_card_issues"], ["FIX-121"])
        self.assertEqual(record["blockers"]["cards"], [])
        self.assertEqual(len(paperclip.requested), 13)
        self.assertIsNotNone(record["finished_at"])

    def test_readable_run_has_no_missing_source(self):
        record, _, _ = collect("s1-temel")
        self.assertEqual(record["missing"], [])
        self.assertFalse(record["data_incomplete"])
        self.assertEqual(record["blockers"]["unread_card_issues"], [])

    def test_unreadable_issue_list_does_not_stop_github(self):
        paperclip = FakePaperclip(load("s2-propr", "paperclip"), issues_error="HTTP 503")
        record, _, _ = collect("s2-propr", paperclip=paperclip)
        self.assertEqual(record["missing"][0], {"source": "paperclip:issues", "status": "eksik", "error": "HTTP 503"})
        self.assertEqual(len(roots(record, "propr:")), 1)
        self.assertEqual(roots(record, "propr:")[0]["issue_ids"], [])
        self.assertEqual(len(roots(record, "propr:")[0]["pull_requests"]), 25)

    def test_unreadable_github_sources_are_marked_per_repo(self):
        github = FakeGitHub(
            load("s2-propr", "github"),
            broken={("workflow", "ornek-org/backend"), ("prs", "ornek-org/backend"), ("runs", "ornek-org/backend")},
        )
        record, _, _ = collect("s2-propr", github=github)
        self.assertEqual([m["source"] for m in record["missing"]], [
            "github:ornek-org/backend:workflow",
            "github:ornek-org/backend:pull_requests",
            "github:ornek-org/backend:main_ci",
        ])
        self.assertEqual({m["status"] for m in record["missing"]}, {"eksik"})
        self.assertEqual(record["blockers"]["common_roots"], [])
        self.assertEqual(len(record["blockers"]["cards"]), 2)

    def test_unexpected_reader_failure_is_also_marked_missing(self):
        class Broken(FakePaperclip):
            def interactions(self, issue):
                raise ValueError("bozuk yanıt")

        record, _, _ = collect("s1-temel", paperclip=Broken(load("s1-temel", "paperclip")))
        self.assertEqual(len(record["missing"]), 13)
        self.assertEqual(record["missing"][0]["status"], "eksik")


class ProprRoot(unittest.TestCase):
    def test_twenty_five_issues_join_one_shared_root(self):
        record, _, _ = collect("s2-propr")
        common = roots(record, "propr:")
        self.assertEqual(len(common), 1)
        root = common[0]
        self.assertEqual(root["blocker_key"], "propr:ornek-org/backend:access")
        self.assertEqual(root["level"], "common")
        self.assertEqual(root["root_cause_code"], "gate.propr_access")
        self.assertEqual(root["issue_ids"], [f"FIX-{n}" for n in range(201, 226)])
        self.assertEqual(root["opened_at"], "2026-11-27T10:00:00Z")
        self.assertEqual(
            [(s["signal"], s["code"]) for s in root["signals"]],
            [("workflow_file", "gate.missing_propr_workflow"), ("ready_pr_stalled", "gate.propr_merge_stalled")],
        )

    def test_each_repo_gets_its_own_root(self):
        record, _, _ = collect("s3-satir-siniri")
        self.assertEqual(
            [(r["blocker_key"], len(r["issue_ids"])) for r in roots(record, "propr:")],
            [("propr:ornek-org/r1:access", 12), ("propr:ornek-org/r2:access", 11), ("propr:ornek-org/r3:access", 10)],
        )

    def test_unverified_installation_falls_back_to_two_signals(self):
        record, _, _ = collect("s2-propr")
        self.assertIn("ProPR kurulumu doğrulanamadı.", record["warnings"])
        self.assertFalse(record["data_incomplete"])
        self.assertNotIn("app_installation", [s["signal"] for s in roots(record, "propr:")[0]["signals"]])

    def test_missing_installation_opens_the_root_alone(self):
        data = {"pullRequests": [{"repository": "ornek-org/backend", "number": 1, "state": "OPEN", "labels": []}], "contents": {}}
        github = FakeGitHub(data, installations=[{"app_slug": "baska-uygulama", "repository_selection": "all"}])
        record, _, _ = collect("s1-temel", github=github)
        root = roots(record, "propr:")[0]
        self.assertEqual([(s["signal"], s["code"]) for s in root["signals"]], [("app_installation", "gate.propr_access")])
        self.assertEqual(root["opened_at"], "2026-11-28T12:00:00Z")
        self.assertNotIn("ProPR kurulumu doğrulanamadı.", record["warnings"])

    def test_healthy_repo_opens_no_root(self):
        data = {"pullRequests": [{"repository": "ornek-org/backend", "number": 1, "state": "OPEN", "labels": []}], "contents": {}}
        github = FakeGitHub(data, installations=[{"app_slug": "ornek-propr", "repository_selection": "all"}])
        record, _, _ = collect("s1-temel", github=github)
        self.assertEqual(record["blockers"]["common_roots"], [])
        self.assertEqual(record["warnings"], [])

    def test_empty_threshold_skips_the_stall_signal(self):
        conf = dict(FAKE_SETTINGS, ready_pr_stall_minutes=None)
        record, _, _ = collect("s2-propr", conf=conf)
        root = roots(record, "propr:")[0]
        self.assertEqual([s["signal"] for s in root["signals"]], ["workflow_file"])
        self.assertEqual(root["opened_at"], "2026-11-28T12:00:00Z")
        self.assertEqual(len(root["issue_ids"]), 25)
        self.assertIn("Birleşmeyen hazır PR eşiği boş. Bu sinyal okunmadı.", record["warnings"])


class ProprProbe(unittest.TestCase):
    def pr(self, **over):
        pr = {
            "repository": "ornek-org/backend", "number": 7, "state": "OPEN", "merged": False,
            "mergeable": "MERGEABLE", "reviewDecision": "APPROVED",
            "statusCheckRollup": [{"status": "COMPLETED", "conclusion": "SUCCESS"}],
            "labels": [{"name": "auto-merge"}],
            "labelEvents": [{"label": "auto-merge", "createdAt": "2026-11-28T11:00:00Z"}],
        }
        pr.update(over)
        return pr

    def test_ready_needs_all_four_conditions(self):
        self.assertTrue(propr.is_ready(self.pr()))
        for change in (
            {"reviewDecision": "REVIEW_REQUIRED"}, {"mergeable": "CONFLICTING"}, {"labels": []},
            {"statusCheckRollup": [{"status": "COMPLETED", "conclusion": "FAILURE"}]},
            {"statusCheckRollup": []}, {"state": "MERGED"},
        ):
            with self.subTest(change=change):
                self.assertFalse(propr.is_ready(self.pr(**change)))

    def test_stall_starts_at_the_threshold(self):
        at = lambda minutes: NOW - dt.timedelta(minutes=minutes)
        label = lambda minutes: [{"label": "auto-merge", "createdAt": at(minutes).isoformat()}]
        self.assertEqual(propr.stalled([self.pr(labelEvents=label(44))], 45, NOW), [])
        self.assertEqual(len(propr.stalled([self.pr(labelEvents=label(45))], 45, NOW)), 1)
        self.assertEqual(propr.stalled([self.pr(labelEvents=label(500))], None, NOW), [])

    def test_last_label_event_counts(self):
        events = [
            {"label": "auto-merge", "createdAt": "2026-11-27T08:00:00Z"},
            {"label": "baska", "createdAt": "2026-11-28T11:59:00Z"},
            {"label": "auto-merge", "createdAt": "2026-11-28T11:50:00Z"},
        ]
        self.assertEqual(propr.stalled([self.pr(labelEvents=events)], 45, NOW), [])

    def test_installation_states(self):
        self.assertEqual(propr.installation_state(None, "x"), "unknown")
        self.assertEqual(propr.installation_state([], None), "unknown")
        self.assertEqual(propr.installation_state([], "x"), "missing")
        self.assertEqual(propr.installation_state([{"app_slug": "x", "repository_selection": "all"}], "x"), "installed")
        self.assertEqual(propr.installation_state([{"app_slug": "x", "repository_selection": "selected"}], "x"), "unknown")
        self.assertEqual(
            propr.installation_state([{"app_slug": "x", "repository_selection": "all", "suspended_at": "2026-11-01T00:00:00Z"}], "x"),
            "missing",
        )

    def test_missing_label_time_is_read_once_per_ready_pr(self):
        data = {"pullRequests": [self.pr(labelEvents=None), self.pr(number=8, labels=[], labelEvents=None)], "contents": {}}
        github = FakeGitHub(data, installations=[{"app_slug": "ornek-propr", "repository_selection": "all"}])
        collect("s1-temel", github=github)
        self.assertEqual(github.label_event_calls, [("ornek-org/backend", 7)])


class MainCi(unittest.TestCase):
    RED = [
        {"conclusion": None, "status": "in_progress", "createdAt": "2026-11-28T11:30:00Z"},
        {"conclusion": "failure", "status": "completed", "createdAt": "2026-11-28T10:00:00Z"},
        {"conclusion": "cancelled", "status": "completed", "createdAt": "2026-11-28T09:00:00Z"},
        {"conclusion": "timed_out", "status": "completed", "createdAt": "2026-11-28T08:00:00Z"},
        {"conclusion": "success", "status": "completed", "createdAt": "2026-11-28T07:00:00Z"},
        {"conclusion": "failure", "status": "completed", "createdAt": "2026-11-28T06:00:00Z"},
    ]

    def test_red_main_opens_a_shared_root(self):
        github = FakeGitHub({"pullRequests": [], "contents": {}}, installations=[{"app_slug": "ornek-propr", "repository_selection": "all"}], main_runs={"ornek-org/backend": self.RED})
        record, _, _ = collect("s1-temel", github=github)
        self.assertEqual(record["blockers"]["common_roots"], [{
            "blocker_key": "repo:ornek-org/backend:main:qual.main_ci_failed",
            "level": "common",
            "root_cause_code": "qual.main_ci_failed",
            "repo": "ornek-org/backend",
            "opened_at": "2026-11-28T08:00:00Z",
            "red_runs": 2,
        }])

    def test_green_main_opens_no_root(self):
        self.assertIsNone(ci.main_ci_root("ornek-org/backend", self.RED[4:]))
        self.assertIsNone(ci.main_ci_root("ornek-org/backend", []))
        self.assertIsNone(ci.main_ci_root("ornek-org/backend", self.RED[:1]))


class Settings(unittest.TestCase):
    def test_threshold_is_empty_in_the_repository(self):
        raw = json.loads(settings.DEFAULT_FILE.read_text(encoding="utf-8"))
        self.assertIsNone(raw["blockerDetection"]["readyPrMergeStall"]["afterMinutes"])
        self.assertIsNone(settings.load(data_dir=Path("/yok/boyle/klasor"))["ready_pr_stall_minutes"])

    def test_local_file_overrides_the_empty_value(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "blocker_settings.json").write_text(
                json.dumps({"blockerDetection": {"readyPrMergeStall": {"afterMinutes": 45}}, "propr": {"appSlug": "ornek-propr"}}),
                encoding="utf-8",
            )
            self.assertEqual(settings.load(data_dir=Path(tmp)), FAKE_SETTINGS)

    def test_threshold_number_is_not_written_in_the_code(self):
        for path in list((BACKEND / "safeboard" / "probe").glob("*.py")) + [BACKEND / "safeboard" / "collect" / "blockers.py"]:
            with self.subTest(path=path.name):
                self.assertIsNone(re.search(r"\b(?:60|3600)\b", path.read_text(encoding="utf-8")))


class RunStore(unittest.TestCase):
    def test_run_is_saved_and_the_page_reads_the_last_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(runs.latest(Path(tmp)))
            first, _, _ = collect("s1-temel")
            second, _, _ = collect("s4-okunamayan-kaynak")
            runs.save(first, Path(tmp))
            runs.save(second, Path(tmp))
            self.assertEqual(runs.latest(Path(tmp)), second)
            lines = Path(tmp, "collect_run.jsonl").read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 2)

    def test_record_carries_trigger_and_times(self):
        record, _, _ = collect("s1-temel")
        self.assertEqual(record["trigger"], "routine")
        self.assertEqual((record["started_at"], record["finished_at"]), ("2026-11-28T12:00:00Z",) * 2)
        with self.assertRaises(ValueError):
            blockers.collect(None, None, [], FAKE_SETTINGS, trigger="cron")

    def test_one_collection_runs_at_a_time(self):
        import threading
        gate, started = threading.Event(), threading.Event()
        calls = []

        def slow(trigger):
            calls.append(trigger)
            started.set()
            gate.wait(5)

        self.assertTrue(blockers.start_once("page_open", slow))
        started.wait(5)
        self.assertFalse(blockers.start_once("page_open", slow))
        gate.set()
        blockers.wait_idle(5)
        self.assertEqual(calls, ["page_open"])
        self.assertTrue(blockers.start_once("refresh", lambda trigger: calls.append(trigger)))
        blockers.wait_idle(5)
        self.assertEqual(calls, ["page_open", "refresh"])


class Boundaries(unittest.TestCase):
    NETWORK = re.compile(r"^\s*(?:import|from)\s+(urllib|subprocess|socket|http|requests|ssl)\b", re.MULTILINE)

    def test_no_propr_database_is_read(self):
        name = "propr" + ".sqlite"
        for folder in ("safeboard", "tests"):
            for path in (BACKEND / folder).rglob("*"):
                if path.is_file() and path.suffix in (".py", ".json", ".md"):
                    with self.subTest(path=str(path.relative_to(BACKEND))):
                        self.assertNotIn(name, path.read_text(encoding="utf-8"))

    def test_network_calls_live_only_in_collect(self):
        for path in (BACKEND / "safeboard" / "probe").glob("*.py"):
            with self.subTest(path=path.name):
                self.assertIsNone(self.NETWORK.search(path.read_text(encoding="utf-8")))
        for name in ("blockers.py", "runs.py", "errors.py"):
            with self.subTest(path=name):
                source = (BACKEND / "safeboard" / "collect" / name).read_text(encoding="utf-8")
                self.assertIsNone(self.NETWORK.search(source))

    def test_no_timer_is_set_up(self):
        for path in list((BACKEND / "safeboard" / "probe").glob("*.py")) + list((BACKEND / "safeboard" / "collect").glob("*.py")):
            with self.subTest(path=path.name):
                source = path.read_text(encoding="utf-8")
                self.assertIsNone(re.search(r"\b(?:Timer|sched|crontab|launchd)\b", source))
                self.assertNotIn("while True", source)


if __name__ == "__main__":
    unittest.main()
