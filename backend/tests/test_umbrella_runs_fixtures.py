"""Fast checks for the fake umbrella run data (AJA-2848).

The checks read the files and compare the expected results with each other.
They do not calculate the measure from the raw records. No test reads Paperclip.
"""
import datetime as dt
import json
import re
import unittest
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from safeboard.timeutil import ts

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "umbrella_runs"
FILES = ("issues.json", "runs.json", "activity.json", "cases.json", "expected.json")

ISSUE = {"id", "identifier", "title", "status", "parentId", "assigneeAgentId", "createdAt", "updatedAt",
         "startedAt", "completedAt", "cancelledAt"}
RUN = {"id", "agentId", "issueId", "invocationSource", "status", "errorCode", "createdAt", "startedAt",
       "finishedAt", "updatedAt", "contextSnapshot"}
ENTRY = {"id", "actorType", "actorId", "action", "entityType", "entityId", "agentId", "runId", "details", "createdAt"}
UMBRELLA = {"issueId", "identifier", "days", "reasons", "noReason", "groups", "total", "ratePercent", "missingPriorStatusCount"}
RUN_RESULT = {"id", "issueId", "counted", "why", "day", "reason", "group", "traces"}

NOT_FINISHED, NEW_RESULT, COMMENT_ONLY = "notFinished", "newResult", "commentOnly"
GROUPS = {NOT_FINISHED, NEW_RESULT, COMMENT_ONLY}
BROKEN = {"failed", "cancelled", "timed_out"}
WAITING = {"queued", "running"}
STALLED = "issue_blocker_stalled"
TRACE_ACTIONS = {"issue.created", "issue.updated", "issue.document_created"}
WHY = {None, "run_not_finished", "issue_not_umbrella"}
TITLES = {
    1: "iki UTC gününe", 2: "+03:00", 3: "Hiç başlamamış", 4: "issue_blocker_stalled", 5: "Yeni alt iş",
    6: "Yalnız yorum", 7: "Hata veren", 8: "alt iş açmış", 9: "Sırada bekleyen", 10: "Hiç koşusu olmayan",
    11: "Alt işi olmayan", 12: "kullanıcının", 13: "Alt işin kendi koşusu",
    14: "İşi almak", 15: "eski durumuna", 16: "işi alır", 17: "done durumuna",
}


def load(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def utc_day(text):
    return ts(text).astimezone(dt.timezone.utc).date().isoformat()


def percent(new_result, total):
    """PO decisions 9 and 10: whole percent, half goes up, no runs gives no rate."""
    if total == 0:
        return None
    return int((Decimal(new_result) * 100 / Decimal(total)).quantize(Decimal(1), rounding=ROUND_HALF_UP))


class UmbrellaRunFixtures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.issues = {i["id"]: i for i in load("issues.json")}
        cls.runs = {r["id"]: r for r in load("runs.json")}
        cls.activity = {e["id"]: e for e in load("activity.json")}
        cls.cases = {c["id"]: c for c in load("cases.json")["cases"]}
        cls.expected = load("expected.json")
        cls.umbrellas = {u["issueId"]: u for u in cls.expected["umbrellas"]}
        cls.results = {r["id"]: r for r in cls.expected["runs"]}
        cls.children = {}
        for issue in cls.issues.values():
            if issue["parentId"]:
                cls.children.setdefault(issue["parentId"], []).append(issue["id"])

    def counted(self, issue_id):
        return [r for r in self.results.values() if r["issueId"] == issue_id and r["counted"]]

    def reason(self, run_id):
        return (self.runs[run_id]["contextSnapshot"] or {}).get("wakeReason")

    def case_runs(self, number):
        return [self.runs[run_id] for run_id in self.cases[number]["runs"]]

    def test_records_have_the_reader_field_names(self):
        self.assertEqual(len(load("issues.json")), len(self.issues))
        self.assertEqual(len(load("runs.json")), len(self.runs))
        self.assertEqual(len(load("activity.json")), len(self.activity))
        for group, fields in ((self.issues, ISSUE), (self.runs, RUN), (self.activity, ENTRY)):
            for record in group.values():
                with self.subTest(record=record["id"]):
                    self.assertEqual(set(record), fields)
        for run in self.runs.values():
            with self.subTest(run=run["id"]):
                self.assertIn(run["issueId"], self.issues)
                self.assertIn(run["status"], BROKEN | WAITING | {"succeeded"})
                self.assertEqual(run["contextSnapshot"]["issueId"], run["issueId"])
                self.assertIsNotNone(ts(run["createdAt"]).tzinfo)
                self.assertEqual(run["finishedAt"] is None, run["status"] in WAITING)
        for entry in self.activity.values():
            with self.subTest(entry=entry["id"]):
                self.assertEqual(entry["entityType"], "issue")
                self.assertIn(entry["entityId"], self.issues)
                self.assertIn(entry["actorType"], {"agent", "user"})
                if entry["actorType"] == "user":
                    self.assertIsNone(entry["runId"])
                if entry["runId"]:
                    self.assertIn(entry["runId"], self.runs)
        for issue in self.issues.values():
            if issue["parentId"]:
                self.assertIn(issue["parentId"], self.issues)

    def test_all_cases_point_at_fixture_records(self):
        self.assertEqual(sorted(self.cases), list(range(1, 18)))
        for number, case in self.cases.items():
            with self.subTest(case=number):
                self.assertEqual(set(case), {"id", "title", "issues", "runs", "activity"})
                self.assertIn(TITLES[number], case["title"])
                self.assertTrue(case["issues"])
                for issue_id in case["issues"]:
                    self.assertIn(issue_id, self.issues)
                    self.assertTrue(issue_id in self.umbrellas or issue_id in self.expected["notUmbrella"])
                for run_id in case["runs"]:
                    self.assertIn(run_id, self.results)
                for entry_id in case["activity"]:
                    self.assertIn(entry_id, self.activity)

    def test_each_case_holds_the_situation_it_names(self):
        started = {r["startedAt"][11:19] for r in self.case_runs(1)}
        self.assertLessEqual({"23:59:59", "00:00:00"}, started)
        self.assertEqual(len({self.results[r["id"]]["day"] for r in self.case_runs(1)}), 2)

        (shifted,) = self.case_runs(2)
        self.assertTrue(shifted["startedAt"].endswith("+03:00"))
        self.assertNotEqual(self.results[shifted["id"]]["day"], shifted["startedAt"][:10])

        (never,) = self.case_runs(3)
        self.assertEqual((never["startedAt"], never["status"]), (None, "cancelled"))
        self.assertEqual(self.results[never["id"]]["day"], utc_day(never["createdAt"]))

        reasons = [self.reason(r["id"]) for r in self.case_runs(4)]
        self.assertGreaterEqual(reasons.count(STALLED), 2)
        self.assertIn(None, reasons)
        self.assertTrue(set(reasons) - {STALLED, None})

        traces = {self.activity[t]["action"] for r in self.case_runs(5) for t in self.results[r["id"]]["traces"]}
        self.assertEqual(traces, TRACE_ACTIONS)
        self.assertEqual({self.results[r["id"]]["group"] for r in self.case_runs(5)}, {NEW_RESULT})

        left = {r["id"]: [e["action"] for e in self.activity.values() if e["runId"] == r["id"]] for r in self.case_runs(6)}
        self.assertIn([], left.values())
        self.assertTrue(any("issue.comment_added" in actions for actions in left.values()))
        self.assertEqual({self.results[run_id]["group"] for run_id in left}, {COMMENT_ONLY})

        self.assertEqual({r["status"] for r in self.case_runs(7)}, BROKEN)

        (broken,) = self.case_runs(8)
        opened = [e for e in self.activity.values() if e["runId"] == broken["id"] and e["action"] == "issue.created"]
        self.assertEqual(broken["status"], "failed")
        self.assertEqual(self.issues[opened[0]["entityId"]]["parentId"], broken["issueId"])
        self.assertEqual(self.results[broken["id"]]["group"], NOT_FINISHED)

        self.assertEqual({r["status"] for r in self.case_runs(9)}, WAITING)
        self.assertEqual({self.results[r["id"]]["counted"] for r in self.case_runs(9)}, {False})

        (empty,) = self.cases[10]["issues"]
        self.assertFalse([r for r in self.runs.values() if r["issueId"] == empty])
        self.assertTrue(self.children[empty])
        self.assertEqual((self.umbrellas[empty]["total"], self.umbrellas[empty]["ratePercent"]), (0, None))
        self.assertEqual(self.umbrellas[empty]["days"], {})

        (lone,) = self.cases[11]["issues"]
        self.assertNotIn(lone, self.children)
        self.assertNotIn(lone, self.umbrellas)
        self.assertEqual({self.results[r["id"]]["why"] for r in self.case_runs(11)}, {"issue_not_umbrella"})

        (run,) = self.case_runs(12)
        (by_user,) = [self.activity[e] for e in self.cases[12]["activity"] if self.activity[e]["actorType"] == "user"]
        self.assertEqual((by_user["entityId"], by_user["runId"]), (run["issueId"], None))
        self.assertIn("status", by_user["details"]["changes"])
        self.assertEqual(by_user["createdAt"][:16], run["startedAt"][:16])
        self.assertEqual(self.results[run["id"]]["group"], COMMENT_ONLY)

        (own,) = self.case_runs(13)
        parent = self.issues[own["issueId"]]["parentId"]
        self.assertIn(parent, self.umbrellas)
        self.assertEqual(self.results[own["id"]]["counted"], False)
        self.assertNotIn(own["id"], [r["id"] for r in self.counted(parent)])

    def test_umbrella_list_follows_the_child_rule(self):
        # PO decision 1: an umbrella issue has at least one child, whatever the child's status is.
        self.assertEqual(set(self.umbrellas), set(self.children))
        self.assertEqual(set(self.expected["notUmbrella"]), set(self.issues) - set(self.children))
        self.assertIn("cancelled", {self.issues[c]["status"] for ids in self.children.values() for c in ids})
        for umbrella in self.umbrellas.values():
            self.assertEqual(set(umbrella), UMBRELLA)
            self.assertEqual(umbrella["identifier"], self.issues[umbrella["issueId"]]["identifier"])

    def test_every_run_has_one_expected_result(self):
        self.assertEqual(set(self.results), set(self.runs))
        for run_id, result in self.results.items():
            run = self.runs[run_id]
            with self.subTest(run=run_id):
                self.assertEqual(set(result), RUN_RESULT)
                self.assertEqual(result["issueId"], run["issueId"])
                self.assertIn(result["why"], WHY)
                # PO decision 4: the day is the UTC day of the start, or of the record when it never started.
                self.assertEqual(result["day"], utc_day(run["startedAt"] or run["createdAt"]))
                self.assertEqual(result["reason"], self.reason(run_id))
                # PO decisions 2 and 3: only finished runs of an umbrella issue count.
                finished = run["status"] not in WAITING
                self.assertEqual(result["counted"], finished and run["issueId"] in self.umbrellas)
                self.assertEqual(result["why"] is None, result["counted"])
                if not finished:
                    self.assertEqual(result["why"], "run_not_finished")
                if not result["counted"]:
                    self.assertEqual((result["group"], result["traces"]), (None, []))
                    continue
                # PO decisions 5 and 6: a broken run is "notFinished" even when it left a trace.
                self.assertIn(result["group"], GROUPS)
                self.assertEqual(result["group"] == NOT_FINISHED, run["status"] in BROKEN)
                self.assertEqual(result["group"] == NEW_RESULT, bool(result["traces"]))

    def test_traces_are_tied_to_the_run_by_its_id(self):
        # PO decision 7: the trace carries the run id and belongs to this umbrella issue.
        for run_id, result in self.results.items():
            for entry_id in result["traces"]:
                entry = self.activity[entry_id]
                with self.subTest(run=run_id, entry=entry_id):
                    self.assertEqual(entry["runId"], run_id)
                    self.assertIn(entry["action"], TRACE_ACTIONS)
                    if entry["action"] == "issue.created":
                        self.assertEqual(self.issues[entry["entityId"]]["parentId"], result["issueId"])
                    else:
                        self.assertEqual(entry["entityId"], result["issueId"])
                    if entry["action"] == "issue.updated":
                        change = entry["details"].get("changes", {}).get("status")
                        after = change["to"] if change else entry["details"]["status"]
                        self.assertNotEqual(after, "in_progress")

    def test_umbrella_totals_match_the_run_results(self):
        for issue_id, umbrella in self.umbrellas.items():
            runs = self.counted(issue_id)
            with self.subTest(issue=issue_id):
                self.assertEqual(set(umbrella["groups"]), GROUPS)
                for group in GROUPS:
                    self.assertEqual(umbrella["groups"][group], sum(1 for r in runs if r["group"] == group))
                days, reasons = {}, {}
                for run in runs:
                    days[run["day"]] = days.get(run["day"], 0) + 1
                    if run["reason"] is not None:
                        reasons[run["reason"]] = reasons.get(run["reason"], 0) + 1
                self.assertEqual(umbrella["days"], days)
                self.assertEqual(umbrella["reasons"], reasons)
                self.assertEqual(umbrella["noReason"], sum(1 for r in runs if r["reason"] is None))
                # PO decisions 8, 9 and 10.
                self.assertEqual(umbrella["total"], len(runs))
                self.assertEqual(umbrella["total"], sum(umbrella["groups"].values()))
                self.assertEqual(umbrella["ratePercent"], percent(umbrella["groups"][NEW_RESULT], umbrella["total"]))

    def test_rate_examples_round_half_up(self):
        examples = {(e["newResult"], e["total"]): e["ratePercent"] for e in self.expected["rateExamples"]}
        self.assertEqual(examples[(118, 665)], 18)
        self.assertIsNone(examples[(0, 0)])
        for (new_result, total), rate in examples.items():
            self.assertEqual(rate, percent(new_result, total))
        # At least one example sits on a half, where round() would go down.
        halves = [e for e in self.expected["rateExamples"] if e["total"] and (e["newResult"] * 200) % e["total"] == 0
                  and (e["newResult"] * 100) % e["total"] and round(e["newResult"] * 100 / e["total"]) != e["ratePercent"]]
        self.assertTrue(halves)

    def test_no_real_name_address_or_secret(self):
        for name in FILES + ("README.md",):
            text = (FIXTURES / name).read_text(encoding="utf-8")
            with self.subTest(file=name):
                self.assertNotIn("@", text)
                self.assertNotRegex(text, r"Team (A|B|SAFe)\b")
                self.assertNotRegex(text, r"\bAJA-\d+" if name != "README.md" else r"\bAJA-(?!2848\b|2843\b)\d+")
                self.assertNotRegex(text, r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
                self.assertNotRegex(text, re.compile(r"bearer |token|api[_-]?key|password|secret|https?://", re.I))

    def test_readme_tells_every_case(self):
        text = (FIXTURES / "README.md").read_text(encoding="utf-8")
        for number in range(1, 18):
            self.assertRegex(text, rf"(?m)^\| {number} \| [^|]{{10,}}\| [^|]{{10,}}\|$")
        for name in FILES:
            self.assertIn(f"`{name}`", text)


if __name__ == "__main__":
    unittest.main()
