"""Shape checks for the fake data of "Ortak nedenle duran işler" (AJA-2855).

Every record is fake. No test reads Paperclip. No grouping code is tested here:
the checks only prove that the files are complete and agree with each other.
"""
import datetime as dt
import json
import pathlib
import re
import unittest

from safeboard.timeutil import ts

DIR = pathlib.Path(__file__).parent / "fixtures" / "stopped_groups"
FILES = ("issues.json", "runs.json", "cases.json", "expected.json")
WINDOW_SECONDS = 600

# Names that the Paperclip API returns. The reader in safeboard/collect/paperclip.py passes them on unchanged.
ISSUE_FIELDS = {"id", "identifier", "title", "status", "projectId", "assigneeAgentId"}
ISSUE_REQUIRED = {"id", "identifier", "title", "status"}
ISSUE_STATUSES = {"backlog", "todo", "in_progress", "in_review", "blocked", "done", "cancelled"}
RUN_FIELDS = {"id", "issueId", "agentId", "status", "errorCode", "createdAt", "startedAt", "finishedAt"}
RUN_REQUIRED = RUN_FIELDS - {"errorCode"}
RUN_STATUSES = {"queued", "scheduled_retry", "running", "succeeded", "interrupted", "failed", "cancelled", "timed_out"}
RECORD_FIELDS = {"errorCode", "count", "issues", "firstStoppedAt", "lastStoppedAt"}
RECORD_ISSUE_FIELDS = {"identifier", "title", "stoppedAt"}
UTC_TEXT = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$")
NOT_LISTED = (10, 11, 12, 13)


def load(name):
    return json.loads((DIR / name).read_text(encoding="utf-8"))


def utc(text):
    return ts(text).astimezone(dt.timezone.utc)


class FixtureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.issues, cls.runs, cls.cases, cls.expected = (load(n) for n in FILES)
        cls.by_identifier = {i["identifier"]: i for i in cls.issues}
        cls.records = {e["no"]: e["records"] for e in cls.expected}

    def case_issues(self, no):
        return next(c for c in self.cases if c["no"] == no)["issues"]

    def run_statuses(self, identifier):
        issue_id = self.by_identifier[identifier]["id"]
        runs = [r for r in self.runs if r["issueId"] == issue_id]
        return [r["status"] for r in sorted(runs, key=lambda r: utc(r["createdAt"]))]

    def gap(self, record_a, record_b):
        return (utc(record_b["firstStoppedAt"]) - utc(record_a["firstStoppedAt"])).total_seconds()


class FilesTest(FixtureTest):
    def test_readme_names_every_case(self):
        readme = (DIR / "README.md").read_text(encoding="utf-8")
        for no in range(1, 18):
            self.assertRegex(readme, rf"(?m)^\| {no} \|", f"README has no row for case {no}")

    def test_no_real_names_or_secrets(self):
        for name in FILES:
            text = (DIR / name).read_text(encoding="utf-8")
            for banned in ("@", "AJA-", "Team ", "token", "Bearer", "http"):
                self.assertNotIn(banned, text, f"{name} contains {banned!r}")


class InputTest(FixtureTest):
    def test_issues_use_paperclip_field_names(self):
        for i in self.issues:
            self.assertLessEqual(set(i), ISSUE_FIELDS, i)
            self.assertLessEqual(ISSUE_REQUIRED, set(i), i)
            self.assertIn(i["status"], ISSUE_STATUSES, i)
            self.assertRegex(i["identifier"], r"^ORN-\d+$")
        for key in ("id", "identifier"):
            values = [i[key] for i in self.issues]
            self.assertEqual(len(values), len(set(values)), f"issue {key} repeats")

    def test_runs_use_paperclip_field_names(self):
        issue_ids = {i["id"] for i in self.issues}
        for r in self.runs:
            self.assertLessEqual(set(r), RUN_FIELDS, r)
            self.assertLessEqual(RUN_REQUIRED, set(r), r)
            self.assertIn(r["status"], RUN_STATUSES, r)
            self.assertIn(r["issueId"], issue_ids, r)
            for key in ("createdAt", "startedAt", "finishedAt"):
                if r[key] is not None:
                    self.assertIsNotNone(utc(r[key]).tzinfo, r)
        ids = [r["id"] for r in self.runs]
        self.assertEqual(len(ids), len(set(ids)), "run id repeats")

    def test_runs_are_newest_first_like_paperclip(self):
        created = [utc(r["createdAt"]) for r in self.runs]
        self.assertEqual(created, sorted(created, reverse=True))

    def test_all_17_cases_exist_and_own_every_issue_once(self):
        self.assertEqual([c["no"] for c in self.cases], list(range(1, 18)))
        owned = [identifier for c in self.cases for identifier in c["issues"]]
        self.assertEqual(sorted(owned), sorted(self.by_identifier))
        for c in self.cases:
            self.assertTrue(c["name"].strip() and c["issues"], c)


class ExpectedTest(FixtureTest):
    def test_every_case_has_expected_records(self):
        self.assertEqual([e["no"] for e in self.expected], list(range(1, 18)))

    def test_record_shape_and_inner_agreement(self):
        runs_of = {}
        for r in self.runs:
            runs_of.setdefault(r["issueId"], []).append(r)
        seen = []
        for no, records in self.records.items():
            for rec in records:
                self.assertEqual(set(rec), RECORD_FIELDS, f"case {no}")
                self.assertEqual(rec["count"], len(rec["issues"]), f"case {no}")
                self.assertGreaterEqual(rec["count"], 1, f"case {no}")
                stops = []
                for item in rec["issues"]:
                    self.assertEqual(set(item), RECORD_ISSUE_FIELDS, f"case {no}")
                    self.assertIn(item["identifier"], self.case_issues(no), f"case {no}")
                    issue = self.by_identifier[item["identifier"]]
                    self.assertEqual(item["title"], issue["title"])
                    self.assertNotIn(issue["status"], ("done", "cancelled"), item)
                    finished = [r["finishedAt"] for r in runs_of[issue["id"]] if r["status"] in ("failed", "timed_out")]
                    if item["stoppedAt"] is None:
                        self.assertIn(None, finished, item)
                    else:
                        self.assertRegex(item["stoppedAt"], UTC_TEXT)
                        self.assertIn(utc(item["stoppedAt"]), [utc(f) for f in finished if f], item)
                        stops.append(utc(item["stoppedAt"]))
                    seen.append(item["identifier"])
                if stops:
                    self.assertEqual(len(stops), rec["count"], f"case {no}: a record mixes known and unknown stop times")
                    self.assertEqual(stops, sorted(stops), f"case {no}: issues are not oldest first")
                    self.assertEqual(utc(rec["firstStoppedAt"]), stops[0], f"case {no}")
                    self.assertEqual(utc(rec["lastStoppedAt"]), stops[-1], f"case {no}")
                    self.assertRegex(rec["firstStoppedAt"], UTC_TEXT)
                    self.assertRegex(rec["lastStoppedAt"], UTC_TEXT)
                    self.assertLessEqual((stops[-1] - stops[0]).total_seconds(), WINDOW_SECONDS, f"case {no}")
                else:
                    self.assertEqual((rec["count"], rec["firstStoppedAt"], rec["lastStoppedAt"]), (1, None, None), f"case {no}")
                if rec["errorCode"] in (None, ""):
                    self.assertEqual(rec["count"], 1, f"case {no}: an issue without a code stays alone")
            last = [utc(rec["lastStoppedAt"]) for rec in records if rec["lastStoppedAt"]]
            self.assertEqual(last, sorted(last, reverse=True), f"case {no}: records are not newest first")
            self.assertEqual(len(last), len(set(last)), f"case {no}: two records share a last stop time")
        self.assertEqual(len(seen), len(set(seen)), "an issue is in two records")
        listed = [i for c in self.cases if c["no"] not in NOT_LISTED for i in c["issues"]]
        self.assertEqual(sorted(seen), sorted(listed), "a stopped issue is in no record")

    def test_case_1_nine_issues_one_record(self):
        (rec,) = self.records[1]
        self.assertEqual((rec["errorCode"], rec["count"]), ("adapter_failed", 9))

    def test_case_2_exactly_600_seconds_joins(self):
        (rec,) = self.records[2]
        self.assertEqual(rec["count"], 2)
        self.assertEqual((utc(rec["lastStoppedAt"]) - utc(rec["firstStoppedAt"])).total_seconds(), 600)
        self.assertNotEqual(rec["errorCode"], self.records[1][0]["errorCode"])

    def test_case_3_601_seconds_opens_a_new_record(self):
        newer, older = self.records[3]
        self.assertEqual((older["count"], newer["count"]), (1, 1))
        self.assertEqual(older["errorCode"], newer["errorCode"])
        self.assertEqual(self.gap(older, newer), 601)

    def test_case_4_window_does_not_slide(self):
        newer, older = self.records[4]
        self.assertEqual((older["count"], newer["count"]), (2, 1))
        self.assertEqual(self.gap(older, newer), 720)
        self.assertEqual((utc(older["lastStoppedAt"]) - utc(older["firstStoppedAt"])).total_seconds(), 480)

    def test_case_5_other_code_inside_the_window_of_case_1(self):
        (rec,), (first,) = self.records[5], self.records[1]
        self.assertNotEqual(rec["errorCode"], first["errorCode"])
        self.assertTrue(first["firstStoppedAt"] <= rec["firstStoppedAt"] <= first["lastStoppedAt"])

    def test_cases_6_and_7_no_code_stays_alone(self):
        self.assertEqual([r["errorCode"] for r in self.records[6]], [None, None])
        minutes = {r["firstStoppedAt"][:16] for r in self.records[6]}
        self.assertEqual(len(minutes), 1, "case 6: the two issues stop in the same minute")
        self.assertEqual([(r["errorCode"], r["count"]) for r in self.records[7]], [("", 1)])

    def test_cases_8_9_15_single_issue_records(self):
        for no in (8, 9, 15):
            (rec,) = self.records[no]
            self.assertEqual(rec["count"], 1, f"case {no}")
            self.assertTrue(rec["errorCode"], f"case {no}")

    def test_cases_10_to_13_are_not_listed(self):
        for no in NOT_LISTED:
            self.assertEqual(self.records[no], [], f"case {no}")

    def test_inputs_of_cases_9_to_13_and_15_keep_their_shape(self):
        """Run statuses of a case, oldest first, and the issue statuses."""
        self.assertEqual(self.run_statuses("ORN-901"), ["timed_out"])
        self.assertEqual(self.run_statuses("ORN-1001"), ["failed", "succeeded"])
        self.assertEqual(self.run_statuses("ORN-1101"), ["failed", "cancelled"])
        self.assertEqual(self.run_statuses("ORN-1201"), ["failed"])
        self.assertEqual(self.run_statuses("ORN-1202"), ["failed"])
        self.assertEqual(self.run_statuses("ORN-1301"), [])
        self.assertEqual(self.run_statuses("ORN-1501"), ["failed", "running"])
        closed = {i: self.by_identifier[i]["status"] for i in self.case_issues(12)}
        self.assertEqual(closed, {"ORN-1201": "done", "ORN-1202": "cancelled"})
        for no in (9, 10, 11, 13, 15):
            for identifier in self.case_issues(no):
                self.assertNotIn(self.by_identifier[identifier]["status"], ("done", "cancelled"), identifier)

    def test_case_14_counts_the_issue_once_at_its_last_run(self):
        (rec,) = self.records[14]
        self.assertEqual(rec["count"], 1)
        issue = self.by_identifier[rec["issues"][0]["identifier"]]
        ends = sorted(utc(r["finishedAt"]) for r in self.runs if r["issueId"] == issue["id"])
        self.assertEqual(len(ends), 2)
        self.assertEqual(utc(rec["issues"][0]["stoppedAt"]), ends[-1])

    def test_case_16_offset_time_lands_in_the_utc_record(self):
        (rec,) = self.records[16]
        self.assertEqual(rec["count"], 2)
        ids = {self.by_identifier[i["identifier"]]["id"] for i in rec["issues"]}
        raw = [r["finishedAt"] for r in self.runs if r["issueId"] in ids]
        self.assertTrue(any(f.endswith("+03:00") for f in raw), raw)

    def test_case_17_missing_end_time_stays_alone(self):
        (rec,) = self.records[17]
        self.assertEqual((rec["count"], rec["firstStoppedAt"], rec["lastStoppedAt"]), (1, None, None))
        self.assertIsNone(rec["issues"][0]["stoppedAt"])


if __name__ == "__main__":
    unittest.main()
