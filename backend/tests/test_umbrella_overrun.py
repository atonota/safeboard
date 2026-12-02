"""Exercise the Kaizen decision against the fake rule settings and run data."""
import builtins
import io
import json
import socket
from datetime import timedelta, timezone
import unittest
from pathlib import Path
from unittest.mock import patch

from safeboard.timeutil import ts
from safeboard.umbrella_runs import calculate_umbrella_runs

FIXTURES = Path(__file__).parent / "fixtures" / "umbrella_kaizen"


def load_fixture(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class UmbrellaOverrunTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.expected = load_fixture("expected.json")
        cls.metrics = calculate_umbrella_runs(
            load_fixture("issues.json"), load_fixture("runs.json"), load_fixture("activity.json")
        )
        cls.now = ts(cls.expected["now"])
        cls.first_full_day = cls.expected["firstFullDay"]

    def test_daily_groups(self):
        metrics = {item["issueId"]: item for item in self.metrics}
        for day in self.expected["days"]:
            with self.subTest(case=day["case"], day=day["day"]):
                counts = metrics[day["issueId"]]["dailyGroups"][day["day"]]
                self.assertEqual(set(counts), {"notFinished", "newResult", "commentOnly"})
                self.assertEqual(sum(counts.values()), day["runs"])
                self.assertEqual(counts["newResult"], day["newResult"])
        for metric in self.metrics:
            for group, total in metric["groups"].items():
                self.assertEqual(sum(day[group] for day in metric["dailyGroups"].values()), total)

    def test_fixture_decisions_without_io(self):
        from safeboard.kaizen.umbrella_overrun import evaluate_umbrella_overrun

        for filename, expected in self.expected["results"].items():
            with self.subTest(filename=filename):
                thresholds = load_fixture(filename)["kaizenRules"]["rules"].get(self.expected["rule"])
                with patch.object(socket, "socket", side_effect=AssertionError("unexpected network I/O")), \
                     patch.object(builtins, "open", side_effect=AssertionError("unexpected file I/O")), \
                     patch.object(io, "open", side_effect=AssertionError("unexpected file I/O")):
                    actual = evaluate_umbrella_overrun(
                        self.metrics, thresholds, self.now, self.first_full_day
                    )
                self.assertEqual(actual, expected)

    def test_current_day_uses_utc(self):
        from safeboard.kaizen.umbrella_overrun import evaluate_umbrella_overrun

        filename = "thresholds_1_both_set.json"
        thresholds = load_fixture(filename)["kaizenRules"]["rules"][self.expected["rule"]]
        same_instant = self.now.astimezone(timezone(timedelta(hours=14)))
        self.assertNotEqual(same_instant.date(), self.now.date())
        self.assertEqual(
            evaluate_umbrella_overrun(self.metrics, thresholds, same_instant, self.first_full_day),
            self.expected["results"][filename],
        )

    def test_invalid_threshold_values(self):
        from safeboard.kaizen.umbrella_overrun import evaluate_umbrella_overrun

        configured = load_fixture("thresholds_1_both_set.json")["kaizenRules"]["rules"][self.expected["rule"]]
        unset = self.expected["results"]["thresholds_2_no_key.json"]
        for key in configured:
            for value in (-1, "1", True, [], float("nan"), float("inf")):
                with self.subTest(key=key, value=value):
                    self.assertEqual(
                        evaluate_umbrella_overrun(
                            self.metrics, dict(configured, **{key: value}), self.now, self.first_full_day
                        ),
                        unset,
                    )
