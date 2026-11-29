"""Test the umbrella run calculation with offline fixtures."""
import unittest

from safeboard.umbrella_runs import calculate_umbrella_runs
from tests.test_umbrella_runs_fixtures import load


class UmbrellaRunCalculation(unittest.TestCase):
    def setUp(self):
        self.issues = load("issues.json")
        self.runs = load("runs.json")
        self.activity = load("activity.json")
        self.expected = load("expected.json")

    def test_all_fixture_totals(self):
        results = calculate_umbrella_runs(self.issues, self.runs, self.activity)
        legacy_results = [{key: value for key, value in result.items() if key != "dailyGroups"}
                          for result in results]
        self.assertEqual(legacy_results, self.expected["umbrellas"])
        for result in results:
            with self.subTest(issue=result["issueId"]):
                self.assertEqual(sum(result["groups"].values()), result["total"])

    def test_each_fixture_run(self):
        runs = {run["id"]: run for run in self.runs}
        cases = load("cases.json")["cases"]
        expected_runs = {run["id"]: run for run in self.expected["runs"]}
        for case in cases:
            for run_id in case["runs"]:
                with self.subTest(case=case["id"], run=run_id):
                    expected = expected_runs[run_id]
                    results = calculate_umbrella_runs(
                        self.issues, [runs[run_id]], self.activity
                    )
                    result = next(
                        (item for item in results if item["issueId"] == expected["issueId"]),
                        None,
                    )
                    if expected["counted"]:
                        self.assertEqual(result["total"], 1)
                        self.assertEqual(result["groups"][expected["group"]], 1)
                        self.assertEqual(result["days"], {expected["day"]: 1})
                        reason = expected["reason"]
                        self.assertEqual(result["reasons"], {reason: 1} if reason else {})
                        self.assertEqual(result["noReason"], int(not reason))
                    elif expected["why"] == "issue_not_umbrella":
                        self.assertIsNone(result)
                    else:
                        self.assertEqual(result["total"], 0)
            if not case["runs"]:
                with self.subTest(case=case["id"]):
                    results = calculate_umbrella_runs(self.issues, [], [])
                    result = next(item for item in results if item["issueId"] in case["issues"])
                    self.assertEqual(result["total"], 0)
                    self.assertIsNone(result["ratePercent"])

    def test_118_results_in_665_runs_round_to_18_percent(self):
        template = next(run for run in self.runs if run["id"] == "run-u2-doc")
        document = next(entry for entry in self.activity if entry["id"] == "act-u2-doc-written")
        runs = [dict(template, id=f"run-{i}") for i in range(665)]
        activity = [dict(document, runId=run["id"]) for run in runs[:118]]
        results = calculate_umbrella_runs(self.issues, runs, activity)
        result = next(item for item in results if item["issueId"] == template["issueId"])
        self.assertEqual(result["groups"], {"notFinished": 0, "newResult": 118, "commentOnly": 547})
        self.assertEqual(result["total"], 665)
        self.assertEqual(result["ratePercent"], 18)

    def test_missing_prior_status_without_run_status_events(self):
        run = next(run for run in self.runs if run["id"] == "run-u2-doc")
        results = calculate_umbrella_runs(self.issues, [run], [])
        result = next(item for item in results if item["issueId"] == run["issueId"])
        self.assertEqual(result["missingPriorStatusCount"], 1)
        self.assertEqual(result["groups"]["commentOnly"], 1)

    def test_half_percent_rounds_up(self):
        template = next(run for run in self.runs if run["id"] == "run-u2-doc")
        document = next(entry for entry in self.activity if entry["id"] == "act-u2-doc-written")
        runs = [dict(template, id=f"run-{i}") for i in range(8)]
        results = calculate_umbrella_runs(self.issues, runs, [dict(document, runId=runs[0]["id"])])
        result = next(item for item in results if item["issueId"] == template["issueId"])
        self.assertEqual(result["ratePercent"], 13)
