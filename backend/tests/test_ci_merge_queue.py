"""AJA-3227: CI must run for GitHub merge queue (merge_group) events."""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CI = ROOT / ".github" / "workflows" / "ci.yml"
BACKUP = ROOT / "docs" / "merge-queue" / "dal-korumasi-yedek-2026-12-22.json"


def top_level_triggers(text: str) -> list[str]:
    block = re.search(r"^on:\n((?:[ \t]+.*\n|\n)+)", text, re.MULTILINE)
    if not block:
        return []
    return re.findall(r"^  ([a-z_]+):", block.group(1), re.MULTILINE)


class CiMergeQueueTest(unittest.TestCase):
    def test_ci_runs_on_merge_group(self) -> None:
        triggers = top_level_triggers(CI.read_text(encoding="utf-8"))
        self.assertIn("merge_group", triggers)
        self.assertIn("pull_request", triggers)
        self.assertIn("push", triggers)

    def test_required_check_name_is_unchanged(self) -> None:
        text = CI.read_text(encoding="utf-8")
        self.assertRegex(text, r"(?m)^  build-and-test:\n    name: build-and-test$")

    def test_branch_protection_backup_names_required_check(self) -> None:
        data = json.loads(BACKUP.read_text(encoding="utf-8"))
        self.assertIn("build-and-test", data["required_status_checks"]["contexts"])


if __name__ == "__main__":
    unittest.main()
