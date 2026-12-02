"""Fast checks for the fake umbrella Kaizen rule data (AJA-2884).

The checks read the files and compare them with each other. The rule code itself
comes in a later task. No test reads Paperclip and no test reads a real threshold file.
"""
import datetime as dt
import json
import re
import unittest
from pathlib import Path

from safeboard.timeutil import ts
from safeboard.umbrella_runs import calculate_umbrella_runs

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "umbrella_kaizen"
THRESHOLD_FILES = ("thresholds_1_both_set.json", "thresholds_2_no_key.json",
                   "thresholds_3_one_null.json", "thresholds_4_other_numbers.json")
FILES = ("issues.json", "runs.json", "activity.json", "cases.json", "expected.json") + THRESHOLD_FILES

ISSUE = {"id", "identifier", "title", "status", "parentId", "assigneeAgentId", "createdAt", "updatedAt",
         "startedAt", "completedAt", "cancelledAt"}
RUN = {"id", "agentId", "issueId", "invocationSource", "status", "errorCode", "createdAt", "startedAt",
       "finishedAt", "updatedAt", "contextSnapshot"}
ENTRY = {"id", "actorType", "actorId", "action", "entityType", "entityId", "agentId", "runId", "details", "createdAt"}
DAY = {"case", "issueId", "identifier", "day", "runs", "newResult", "ratePercent"}
MATCH = {"issueId", "identifier", "day", "runs", "ratePercent"}
RESULT = {"thresholdState", "runsPerDayOver", "newResultRatePercentUnder", "matches"}

RULE = "umbrella_overrun"
RUN_KEY, RATE_KEY = "runsPerDayOver", "newResultRatePercentUnder"
SET, NOT_SET = "eşik ayarlı", "eşik ayarlanmadı"
BROKEN = {"failed", "cancelled", "timed_out"}
FINISHED = BROKEN | {"succeeded"}
WAITING = {"queued", "running"}
# How many days of each case hold the rule with the first threshold file (the task lists them).
CANDIDATE_DAYS = {1: 1, 2: 0, 3: 0, 4: 0, 5: 0, 6: 2, 7: 0, 8: 2, 9: 0, 10: 0, 11: 0}
TITLES = {1: "126", 2: "oranı eşikten yüksek", 3: "eşiği aşmaz", 4: "koşu eşiğine tam eşit",
          5: "oran eşiğine tam eşit", 6: "iki ayrı bitmiş gün", 7: "süren gün", 8: "İki ayrı şemsiye iş",
          9: "hiç koşusu yok", 10: "23:59:59", 11: "ilk gün eksik"}


def load(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def utc_day(text):
    return ts(text).astimezone(dt.timezone.utc).date().isoformat()


def percent(new_result, total):
    """Whole percent, half goes up (the rounding of AJA-2849)."""
    whole, rest = divmod(new_result * 100, total)
    return whole + int(2 * rest >= total)


def table(text, heading):
    """Return the cells of the body rows of the first table under a README heading."""
    section = text.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
    rows = [line for line in section.splitlines() if line.startswith("|")]
    return [[cell.strip().strip("`") for cell in row.strip("|").split("|")] for row in rows[2:]]


def thresholds(name):
    """Return the two values, or None when either one is missing (PO decisions 6 and 7)."""
    rule = ((load(name).get("kaizenRules") or {}).get("rules") or {}).get(RULE) or {}
    values = (rule.get(RUN_KEY), rule.get(RATE_KEY))
    usable = all(isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0 for v in values)
    return values if usable else None


class UmbrellaKaizenFixtures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.issue_list = load("issues.json")
        cls.run_list = load("runs.json")
        cls.activity_list = load("activity.json")
        cls.issues = {i["id"]: i for i in cls.issue_list}
        cls.runs = {r["id"]: r for r in cls.run_list}
        cls.activity = {e["id"]: e for e in cls.activity_list}
        cls.cases = {c["id"]: c for c in load("cases.json")["cases"]}
        cls.expected = load("expected.json")
        cls.days = {(d["issueId"], d["day"]): d for d in cls.expected["days"]}
        cls.umbrellas = {i["parentId"] for i in cls.issue_list if i["parentId"]}
        # A plain count from the raw records: finished runs and runs that wrote a document.
        wrote = {e["runId"] for e in cls.activity_list
                 if e["action"] == "issue.document_created" and e["entityId"] in cls.umbrellas}
        cls.raw = {}
        for run in cls.run_list:
            if run["status"] in WAITING:
                continue
            key = (run["issueId"], utc_day(run["startedAt"]))
            count = cls.raw.setdefault(key, {"runs": 0, "newResult": 0, "broken": 0})
            count["runs"] += 1
            count["newResult"] += run["id"] in wrote and run["status"] == "succeeded"
            count["broken"] += run["status"] in BROKEN
        cls.readme = (FIXTURES / "README.md").read_text(encoding="utf-8")

    def matches(self, name):
        return self.expected["results"][name]["matches"]

    def test_records_have_the_reader_field_names(self):
        self.assertEqual(len(self.issue_list), len(self.issues))
        self.assertEqual(len(self.run_list), len(self.runs))
        self.assertEqual(len(self.activity_list), len(self.activity))
        for group, fields in ((self.issues, ISSUE), (self.runs, RUN), (self.activity, ENTRY)):
            for record in group.values():
                self.assertEqual(set(record), fields, record["id"])
        for issue in self.issues.values():
            if issue["parentId"]:
                self.assertIn(issue["parentId"], self.issues)
        for run in self.runs.values():
            self.assertIn(run["issueId"], self.umbrellas, run["id"])
            self.assertIn(run["status"], FINISHED | WAITING, run["id"])
            self.assertEqual(run["finishedAt"] is None, run["status"] in WAITING, run["id"])
            self.assertTrue(run["startedAt"].endswith("Z"), run["id"])
            self.assertEqual(run["contextSnapshot"]["issueId"], run["issueId"])
            self.assertLess(ts(run["startedAt"]), ts(self.expected["now"]), run["id"])
        for entry in self.activity.values():
            self.assertEqual(entry["entityType"], "issue")
            self.assertIn(entry["entityId"], self.issues)
            self.assertIn(entry["runId"], self.runs)

    def test_clock_and_first_full_day_are_written(self):
        expected = self.expected
        self.assertEqual(expected["rule"], RULE)
        self.assertEqual(expected["currentDay"], utc_day(expected["now"]))
        # PO decision 9: the first day that was read can be cut, so the rule starts one day later.
        first_read = min(utc_day(r["startedAt"]) for r in self.run_list)
        self.assertEqual(expected["firstReadDay"], first_read)
        next_day = dt.date.fromisoformat(first_read) + dt.timedelta(days=1)
        self.assertEqual(expected["firstFullDay"], next_day.isoformat())
        self.assertLess(expected["firstFullDay"], expected["currentDay"])
        # Both ends of the window hold a day that is a candidate, so an off-by-one rule fails.
        last_finished = dt.date.fromisoformat(expected["currentDay"]) - dt.timedelta(days=1)
        held = {m["day"] for m in self.matches(THRESHOLD_FILES[0])}
        self.assertLessEqual({expected["firstFullDay"], last_finished.isoformat()}, held)

    def test_expected_days_match_the_raw_records(self):
        self.assertEqual(len(self.expected["days"]), len(self.days))
        self.assertEqual(set(self.days), set(self.raw))
        for key, day in self.days.items():
            with self.subTest(day=key):
                self.assertEqual(set(day), DAY)
                self.assertEqual(day["identifier"], self.issues[day["issueId"]]["identifier"])
                self.assertEqual((day["runs"], day["newResult"]), (self.raw[key]["runs"], self.raw[key]["newResult"]))
                self.assertEqual(day["ratePercent"], percent(day["newResult"], day["runs"]))
                self.assertIn(key, [(d["issueId"], d["day"]) for d in self.cases[day["case"]]["days"]])

    def test_the_run_measure_function_reads_the_data(self):
        # The next task gives these records to calculate_umbrella_runs. The day counts must agree.
        summaries = {s["issueId"]: s for s in calculate_umbrella_runs(self.issue_list, self.run_list, self.activity_list)}
        self.assertEqual(set(summaries), self.umbrellas)
        for issue_id, summary in summaries.items():
            with self.subTest(issue=issue_id):
                mine = {day: d for (issue, day), d in self.days.items() if issue == issue_id}
                self.assertEqual(summary["days"], {day: d["runs"] for day, d in mine.items()})
                self.assertEqual(summary["groups"]["newResult"], sum(d["newResult"] for d in mine.values()))
        # The function has no group counts per day yet. Runs of one day give that day's groups.
        for (issue_id, day), expected in self.days.items():
            with self.subTest(issue=issue_id, day=day):
                runs = [r for r in self.run_list if r["issueId"] == issue_id and utc_day(r["startedAt"]) == day]
                (summary,) = [s for s in calculate_umbrella_runs(self.issue_list, runs, self.activity_list)
                              if s["issueId"] == issue_id]
                self.assertEqual((summary["total"], summary["groups"]["newResult"], summary["ratePercent"]),
                                 (expected["runs"], expected["newResult"], expected["ratePercent"]))

    def test_all_cases_point_at_fixture_records(self):
        self.assertEqual(sorted(self.cases), list(range(1, 12)))
        for number, case in self.cases.items():
            with self.subTest(case=number):
                self.assertEqual(set(case), {"id", "title", "issues", "days"})
                self.assertIn(TITLES[number], case["title"])
                self.assertTrue(case["issues"])
                for issue_id in case["issues"]:
                    self.assertIn(issue_id, self.umbrellas)
                for day in case["days"]:
                    self.assertIn(day["issueId"], case["issues"])
                    self.assertIn((day["issueId"], day["day"]), self.days)

    def test_every_case_has_its_expected_answer(self):
        first = {(m["issueId"], m["day"]) for m in self.matches(THRESHOLD_FILES[0])}
        for number, case in self.cases.items():
            with self.subTest(case=number):
                held = [d for d in case["days"] if (d["issueId"], d["day"]) in first]
                self.assertEqual(len(held), CANDIDATE_DAYS[number])

    def test_each_case_holds_the_situation_it_names(self):
        run_over, rate_under = thresholds(THRESHOLD_FILES[0])
        expected = self.expected

        def days(number):
            return [self.days[(d["issueId"], d["day"])] for d in self.cases[number]["days"]]

        (one,) = days(1)
        self.assertEqual((one["runs"], one["newResult"]), (126, 1))
        (two,) = days(2)
        self.assertTrue(two["runs"] > run_over and two["ratePercent"] > rate_under)
        (three,) = days(3)
        self.assertTrue(three["runs"] < run_over and three["ratePercent"] < rate_under)
        (four,) = days(4)
        self.assertTrue(four["runs"] == run_over and four["ratePercent"] < rate_under)
        # Runs that have not finished are not counted. Counting them would pass the threshold.
        waiting = [r for r in self.run_list if r["issueId"] == four["issueId"] and r["status"] in WAITING]
        self.assertEqual({r["status"] for r in waiting}, WAITING)
        self.assertEqual({utc_day(r["startedAt"]) for r in waiting}, {four["day"]})
        exact, rounded = days(5)
        for five in (exact, rounded):
            self.assertTrue(five["runs"] > run_over and five["ratePercent"] == rate_under)
        # The first day sits on the threshold exactly. The second day gets there by rounding up.
        self.assertEqual(exact["newResult"] * 100, rate_under * exact["runs"])
        self.assertLess(rounded["newResult"] * 100, rate_under * rounded["runs"])

        self.assertEqual(len({d["issueId"] for d in days(6)}), 1)
        self.assertEqual(len({d["day"] for d in days(6)}), 2)
        (seven,) = days(7)
        self.assertEqual(seven["day"], expected["currentDay"])
        self.assertTrue(seven["runs"] > run_over and seven["ratePercent"] < rate_under)
        self.assertEqual(len({d["issueId"] for d in days(8)}), 2)
        self.assertEqual(len({d["day"] for d in days(8)}), 1)

        (empty,) = self.cases[9]["issues"]
        self.assertEqual(self.cases[9]["days"], [])
        self.assertFalse([r for r in self.run_list if r["issueId"] == empty])

        (issue,) = self.cases[10]["issues"]
        clock = {r["startedAt"][11:19] for r in self.run_list if r["issueId"] == issue}
        self.assertLessEqual({"23:59:59", "00:00:00"}, clock)
        split = days(10)
        self.assertEqual(len(split), 2)
        self.assertEqual(dt.date.fromisoformat(split[1]["day"]) - dt.date.fromisoformat(split[0]["day"]), dt.timedelta(days=1))
        self.assertGreater(sum(d["runs"] for d in split), run_over)
        self.assertTrue(all(d["runs"] < run_over for d in split))
        self.assertTrue(all(d["ratePercent"] < rate_under for d in split))

        (eleven,) = days(11)
        self.assertEqual(eleven["day"], expected["firstReadDay"])
        self.assertTrue(eleven["runs"] > run_over and eleven["ratePercent"] < rate_under)

    def test_threshold_files_cover_the_four_situations(self):
        first, missing, half, other = (load(name) for name in THRESHOLD_FILES)
        for content in (first, missing, half, other):
            self.assertIs(content["fake"], True)
        self.assertNotIn(RULE, missing["kaizenRules"]["rules"])
        rule = half["kaizenRules"]["rules"][RULE]
        self.assertEqual(set(rule), {RUN_KEY, RATE_KEY})
        self.assertEqual(sorted(v is None for v in rule.values()), [False, True])
        self.assertIsNone(thresholds(THRESHOLD_FILES[1]))
        self.assertIsNone(thresholds(THRESHOLD_FILES[2]))
        for a, b in zip(thresholds(THRESHOLD_FILES[0]), thresholds(THRESHOLD_FILES[3])):
            self.assertNotEqual(a, b)

    def test_expected_results_follow_the_rule(self):
        self.assertEqual(set(self.expected["results"]), set(THRESHOLD_FILES))
        order = {issue["id"]: n for n, issue in enumerate(self.issue_list)}
        for name in THRESHOLD_FILES:
            result = self.expected["results"][name]
            values = thresholds(name)
            with self.subTest(file=name):
                self.assertEqual(set(result), RESULT)
                if values is None:
                    self.assertEqual(result, {"thresholdState": NOT_SET, RUN_KEY: None, RATE_KEY: None, "matches": []})
                    continue
                self.assertEqual(result["thresholdState"], SET)
                self.assertEqual((result[RUN_KEY], result[RATE_KEY]), values)
                # PO decisions 5, 8 and 9: strictly over, strictly under, a finished and whole day.
                held = [d for d in self.expected["days"]
                        if d["runs"] > values[0] and d["ratePercent"] < values[1]
                        and self.expected["firstFullDay"] <= d["day"] < self.expected["currentDay"]]
                held.sort(key=lambda d: (order[d["issueId"]], d["day"]))
                self.assertEqual(result["matches"], [{field: d[field] for field in sorted(MATCH)} for d in held])
                for match in result["matches"]:
                    self.assertEqual(set(match), MATCH)

    def test_first_and_fourth_file_give_different_lists(self):
        first = {(m["issueId"], m["day"]) for m in self.matches(THRESHOLD_FILES[0])}
        fourth = {(m["issueId"], m["day"]) for m in self.matches(THRESHOLD_FILES[3])}
        self.assertTrue(first - fourth)
        self.assertTrue(fourth - first)

    def test_no_real_name_address_or_secret(self):
        for name in FILES + ("README.md",):
            text = (FIXTURES / name).read_text(encoding="utf-8")
            with self.subTest(file=name):
                self.assertNotIn("@", text)
                self.assertNotRegex(text, r"Team (A|B|SAFe)\b")
                self.assertNotRegex(text, r"\bAJA-\d+" if name != "README.md" else r"\bAJA-(?!2884\b|2845\b|2849\b)\d+")
                self.assertNotRegex(text, r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
                self.assertNotRegex(text, re.compile(r"bearer |token|api[_-]?key|password|secret|https?://", re.I))

    def test_readme_names_every_file_and_the_warning(self):
        for name in FILES:
            self.assertIn(f"`{name}`", self.readme)
        self.assertIn("müşterinin eşiği değildir", self.readme)
        rows = {row[0]: row[2:] for row in table(self.readme, "Sahte ayar dosyasının biçimi")}
        first, fourth = thresholds(THRESHOLD_FILES[0]), thresholds(THRESHOLD_FILES[3])
        self.assertEqual(rows, {RUN_KEY: [str(first[0]), str(fourth[0])], RATE_KEY: [str(first[1]), str(fourth[1])]})

    def test_readme_works_out_every_day(self):
        by_number = {i["identifier"]: i["id"] for i in self.issue_list}
        rows = table(self.readme, "Günlerin hesabı")
        self.assertEqual(len(rows), len(self.days))
        for case, identifier, day, new_result, comment, broken, total, sum_text, rate in rows:
            key = (by_number[identifier], day)
            with self.subTest(day=key):
                expected, raw = self.days[key], self.raw[key]
                self.assertEqual((int(case), int(new_result), int(total)), (expected["case"], expected["newResult"], expected["runs"]))
                self.assertEqual(int(broken), raw["broken"])
                self.assertEqual(int(new_result) + int(comment) + int(broken), int(total))
                self.assertTrue(sum_text.startswith(f"{new_result} bölü {total},"), sum_text)
                self.assertEqual(rate, f"yüzde {expected['ratePercent']}")
        self.assertEqual(len({(row[1], row[2]) for row in rows}), len(rows))

    def test_readme_gives_the_answer_of_every_case(self):
        rows = table(self.readme, "On bir durum ve birinci dosyanın sonucu")
        self.assertEqual([int(row[0]) for row in rows], list(range(1, 12)))
        for number, _, sum_text, answer in rows:
            with self.subTest(case=number):
                self.assertGreater(len(sum_text), 10)
                self.assertEqual(answer.startswith("Evet"), CANDIDATE_DAYS[int(number)] > 0)
                self.assertEqual(answer.startswith("Hayır"), CANDIDATE_DAYS[int(number)] == 0)
        listed = re.findall(r"(?m)^\d+\. `(ORN-\d+)`, (\d{4}-\d\d-\d\d), (\d+) koşu, yüzde (\d+)\.$", self.readme)
        first = [(m["identifier"], m["day"], str(m["runs"]), str(m["ratePercent"])) for m in self.matches(THRESHOLD_FILES[0])]
        self.assertEqual(listed, first)

    def test_readme_gives_the_answer_of_the_fourth_file(self):
        rows = table(self.readme, "Dördüncü dosyanın sonucu")
        held = {(m["identifier"], m["day"]) for m in self.matches(THRESHOLD_FILES[3])}
        expected = {(d["identifier"], d["day"]): d for d in self.expected["days"]}
        self.assertEqual(sorted((row[0], row[1]) for row in rows), sorted(expected))
        for identifier, day, runs, rate, sum_text, answer in rows:
            with self.subTest(day=(identifier, day)):
                self.assertEqual((int(runs), rate), (expected[(identifier, day)]["runs"], f"yüzde {expected[(identifier, day)]['ratePercent']}"))
                self.assertGreater(len(sum_text), 10)
                self.assertEqual(answer, "Evet" if (identifier, day) in held else "Hayır")


if __name__ == "__main__":
    unittest.main()
