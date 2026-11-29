"""Fast integrity checks for the synthetic blocker scenarios."""
import json
import re
import unittest
from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures" / "blockers"
SCENARIOS = {
    "s1-temel": {1, 2, 3, 6, 8},
    "s2-propr": {4, 5},
    "s3-satir-siniri": {9},
    "s4-okunamayan-kaynak": {7},
}
WIDGETS = {"customer_decision", "most_blocked", "oldest", "cross_team", "infrastructure"}
ISSUE = re.compile(r"\bFIX-\d+\b")
PRIVATE_DATA = re.compile(
    r"\bAJA-\d+\b|[\w.+-]+@[\w.-]+\.\w+|"
    r"\b(?:gh[pousr]_|github_pat_|sk-|pcp_)[\w-]{8,}|\bBearer\s+[\w.-]{8,}",
    re.IGNORECASE,
)


class BlockerFixtures(unittest.TestCase):
    def read_json(self, path):
        content = path.read_text(encoding="utf-8")
        self.assertIsNone(PRIVATE_DATA.search(content), path)
        return json.loads(content)

    def test_scenario_integrity(self):
        self.assertEqual({p.name for p in FIXTURES.iterdir() if p.is_dir()}, set(SCENARIOS))
        expected = self.read_json(FIXTURES / "expected.json")
        self.assertEqual(set(expected["scenarios"]), set(SCENARIOS))
        self.assertEqual(set(expected["assumptions"]), {f"V{i}" for i in range(1, 14)})
        for name, examples in SCENARIOS.items():
            with self.subTest(scenario=name):
                folder = FIXTURES / name
                sources = {p.name: self.read_json(p) for p in folder.glob("*.json")}
                self.assertEqual(set(sources), {"paperclip.json", "github.json"})
                scenario = expected["scenarios"][name]
                self.assertEqual(set(scenario["examples"]), examples)
                issue_ids = {issue["identifier"] for issue in sources["paperclip.json"]["issues"]}
                self.assertTrue(set(ISSUE.findall(json.dumps(scenario))) <= issue_ids)
                root_keys = {root["blocker_key"] for root in scenario["blockers"]}
                self.assertEqual(set(scenario["widgets"]), WIDGETS)
                for widget in scenario["widgets"].values():
                    self.assertEqual(widget["total"], len(widget["rows"]))
                    self.assertEqual(len(widget["rows"]), len(set(widget["rows"])))
                    self.assertTrue(set(widget["rows"]) <= root_keys)
                    if name == "s3-satir-siniri":
                        self.assertGreater(len(widget["rows"]), 5)

    def test_diamond_and_shared_propr_counts(self):
        scenarios = self.read_json(FIXTURES / "expected.json")["scenarios"]
        diamond = next(
            root for root in scenarios["s1-temel"]["blockers"]
            if root["blocker_key"] == "issue:FIX-103"
        )
        self.assertEqual((diamond["direct_waiting"], diamond["indirect_waiting"]), (2, 1))
        common = [
            root for root in scenarios["s2-propr"]["blockers"] if root["level"] == "common"
        ]
        self.assertEqual(len(common), 1)
        self.assertEqual(common[0]["blocker_key"], "propr:ornek-org/backend:access")
        self.assertEqual(common[0]["direct_waiting"], 25)
