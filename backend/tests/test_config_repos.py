"""The default of SAFEBOARD_REPOS names the renamed repositories (AJA-4608)."""
import importlib
import os
import re
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
EXPECTED = ["atonota/corecore", "atonota/corecore-web"]


class ReposDefaultTest(unittest.TestCase):
    def test_default_repos_use_new_names(self):
        env = {k: v for k, v in os.environ.items() if k != "SAFEBOARD_REPOS"}
        with mock.patch.dict(os.environ, env, clear=True):
            from safeboard import config
            config = importlib.reload(config)
            self.assertEqual(config.REPOS, EXPECTED)

    def test_readme_states_same_default(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        match = re.search(r"\| `SAFEBOARD_REPOS` \| `([^`]*)` \|", readme)
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), ",".join(EXPECTED))


if __name__ == "__main__":
    unittest.main()
