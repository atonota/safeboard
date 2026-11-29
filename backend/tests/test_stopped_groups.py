import json
import unittest
from pathlib import Path

from safeboard.stopped_groups import group_stopped_issues

FIXTURES = Path(__file__).parent / "fixtures" / "stopped_groups"


def load_fixture(name):
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))


class StoppedGroupsTest(unittest.TestCase):
    def test_fixture_cases(self):
        issues = load_fixture("issues")
        runs = load_fixture("runs")
        expected = {case["no"]: case["records"] for case in load_fixture("expected")}

        for case in load_fixture("cases"):
            with self.subTest(case=case["no"], description=case["name"]):
                selected = [issue for issue in issues if issue["identifier"] in case["issues"]]
                self.assertEqual(group_stopped_issues(selected, runs), expected[case["no"]])

    def test_combined_cases_preserve_unique_issues_and_record_order(self):
        issues = load_fixture("issues")
        runs = load_fixture("runs")
        records = group_stopped_issues(issues, runs)
        expected = [record for case in load_fixture("expected") for record in case["records"]]
        self.assertCountEqual(records, expected)
        identifiers = [issue["identifier"] for record in records for issue in record["issues"]]
        self.assertEqual(len(identifiers), len(set(identifiers)))
        times = [record["lastStoppedAt"] for record in records if record["lastStoppedAt"]]
        self.assertEqual(times, sorted(times, reverse=True))
        self.assertEqual(records, group_stopped_issues(issues, runs))
        self.assertEqual(records, group_stopped_issues(reversed(issues), reversed(runs)))

    def test_queued_run_does_not_change_result(self):
        issues = load_fixture("issues")
        runs = load_fixture("runs")
        queued = {"issueId": "issue-1501", "status": "queued", "createdAt": "2026-01-05T20:03:00Z"}
        self.assertEqual(group_stopped_issues(issues, [queued, *runs]), group_stopped_issues(issues, runs))
