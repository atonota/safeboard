"""Check the synthetic input and expected output for the blocker report."""
import json
import unittest
from datetime import datetime

from tests.test_blocker_fixtures import FIXTURES, PRIVATE_DATA


class BlockerReportFixtures(unittest.TestCase):
    def load_fixture(self, name):
        content = (FIXTURES / name).read_text(encoding="utf-8")
        self.assertIsNone(PRIVATE_DATA.search(content))
        return json.loads(content)

    def test_common_root_matches_legacy_scenario(self):
        source = self.load_fixture("report_input.json")
        report = self.load_fixture("expected_report.json")
        key = "propr:ornek-org/backend:access"
        legacy = self.load_fixture("expected.json")["scenarios"]["s2-propr"]["blockers"]
        legacy_root = next(row for row in legacy if row["blocker_key"] == key)
        report_root = next(row for row in source["blockers"] if row["blocker_key"] == key)

        # The report adds fields for cause evidence, stage, and project filtering.
        report_fields = {"root_cause_basis", "stage", "escalation_step", "project_ids"}
        self.assertEqual(
            {field: value for field, value in report_root.items() if field not in report_fields},
            legacy_root,
        )
        self.assertEqual(report["backlog_totals"][key], 27)

    def test_report_input_and_expected_rows(self):
        source = self.load_fixture("report_input.json")
        report = self.load_fixture("expected_report.json")
        roots = {row["blocker_key"]: row for row in source["blockers"]}
        self.assertEqual(len(roots), len(source["blockers"]))
        self.assertEqual(
            {row["primary_class"] for row in roots.values()},
            {"karar", "altyapı", "kota", "test", "bağımlılık", "belirsiz tanım", "kapasite", "süreç"},
        )
        self.assertEqual({row["owner_kind"] for row in roots.values()}, {"agent", "human", "role", "none"})
        self.assertEqual({row["escalation_step"] for row in roots.values()}, {0, 2, 4})
        self.assertEqual({row["root_cause_basis"] for row in roots.values()}, {"rule", "recorded"})
        self.assertGreaterEqual(len({p for row in roots.values() for p in row["project_ids"]}), 3)
        self.assertTrue(any(row.get("warnings") for row in roots.values()))
        as_of = datetime.fromisoformat(source["as_of"].replace("Z", "+00:00"))
        openings = [
            datetime.fromisoformat(value.replace("Z", "+00:00"))
            for value in source["recurrence_openings"]
        ]
        self.assertEqual(len(openings), 3)
        self.assertEqual(openings, sorted(set(openings)))
        self.assertTrue(all(0 <= (as_of - date).total_seconds() < 30 * 86400 for date in openings))

        default = report["default"]["rows"]
        self.assertEqual(report["default"]["sort"], "most_blocked")
        self.assertCountEqual(default, roots)
        self.assertEqual(default, sorted(roots, key=lambda key: (
            -roots[key]["direct_waiting"] - roots[key]["indirect_waiting"],
            -roots[key]["direct_waiting"], -roots[key]["age_hours"], key,
        )))
        self.assertEqual(set(report["filters"]), {
            "primary_class", "team", "stage", "owner_kind", "project",
            "common_only", "include_backlog",
        })
        fields = {"team": "root_team", "project": "project_ids"}
        for name, cases in report["filters"].items():
            for value, rows in cases.items():
                with self.subTest(name=name, value=value):
                    self.assertEqual(len(rows), len(set(rows)))
                    self.assertTrue(set(rows) <= set(roots))
                    if name not in {"common_only", "include_backlog"}:
                        field = fields.get(name, name)
                        self.assertEqual(rows, [
                            key for key in default
                            if value in (roots[key][field] if name == "project" else [roots[key][field]])
                        ])
        self.assertEqual(set(report["sorts"]), {"age", "escalation_step"})
        for sort, field in (("age", "age_hours"), ("escalation_step", "escalation_step")):
            self.assertEqual(report["sorts"][sort], sorted(default, key=lambda key: -roots[key][field]))
        totals = {
            key: sum(roots[key][field] for field in ("direct_waiting", "indirect_waiting", "backlog_waiting"))
            for key in default
        }
        self.assertEqual(report["backlog_totals"], totals)
        self.assertEqual(report["filters"]["include_backlog"]["true"], sorted(default, key=lambda key: (
            -totals[key], -roots[key]["direct_waiting"], -roots[key]["age_hours"], key,
        )))
        self.assertEqual(report["filters"]["include_backlog"]["false"], default)
        self.assertEqual(report["filters"]["common_only"]["false"], default)

        common = next(key for key, row in roots.items() if row["level"] == "common")
        legacy = self.load_fixture("expected.json")["scenarios"][source["shared_root_scenario"]]["blockers"]
        self.assertEqual(report["filters"]["common_only"]["true"], [common])
        children = [row["blocker_key"] for row in legacy if row.get("common_root_key") == common]
        self.assertEqual(len(children), 25)
        self.assertCountEqual(report["expanded_rows"][common], children)
        self.assertEqual(roots[common]["direct_waiting"], len(children))

        key, detail = next(iter(report["details"].items()))
        self.assertEqual(roots[key]["recurrence_count"], len(openings))
        self.assertEqual(set(detail), {"waiting", "stage_history", "root_cause", "actions"})
        self.assertEqual(set(detail["waiting"]), {"direct", "indirect"})
        self.assertEqual(detail["waiting"], source["detail_signals"][key]["waiting"])
        self.assertGreater(len(detail["stage_history"]), 1)
        self.assertEqual(detail["stage_history"][-1]["stage"], roots[key]["stage"])
        self.assertTrue(all({"stage", "at", "actor"} == set(item) for item in detail["stage_history"]))
        self.assertEqual(detail["root_cause"]["code"], roots[key]["root_cause_code"])
        self.assertEqual(detail["root_cause"]["basis"], roots[key]["root_cause_basis"])
        self.assertTrue(detail["actions"])
