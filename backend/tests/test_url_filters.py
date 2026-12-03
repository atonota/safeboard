import datetime as dt
import unittest

from safeboard.web.filters import parse_filters


class UrlFilterTest(unittest.TestCase):
    def test_shared_values_and_legacy_team(self):
        filters = parse_filters("team=team-a&agent=id-1,id-2&status=blocked,wrong&range=7d")
        self.assertEqual(filters.team, "Team A")
        self.assertEqual(filters.agents, ("id-1", "id-2"))
        self.assertEqual(filters.statuses, ("blocked",))
        self.assertEqual(filters.range, "7d")
        self.assertEqual(parse_filters("team=Team%20B").team, "Team B")

    def test_invalid_dates_fall_back_to_sprint(self):
        self.assertEqual(parse_filters("range=custom&from=2026-02-30&to=2026-03-01").range, "sprint")
        self.assertEqual(parse_filters("range=custom&from=2026-03-02&to=2026-03-01").range, "sprint")
        valid = parse_filters("range=custom&from=2026-03-01&to=2026-03-02")
        self.assertEqual(valid.start, dt.date(2026, 3, 1))
