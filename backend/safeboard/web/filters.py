"""Query contract for the board and its individual views."""
import datetime as dt
import re
from dataclasses import dataclass
from typing import Optional
from urllib.parse import parse_qs

from safeboard.timeutil import team_of, ts

TEAMS = {"team-a": "Team A", "team-b": "Team B", "team-safe": "Team SAFe", "other": "Diğer"}
STATUSES = {"backlog", "todo", "in_progress", "in_review", "blocked", "done", "cancelled"}
AGENT_ID = re.compile(r"[A-Za-z0-9_-]{1,128}")
ISO_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def date_value(value):
    try:
        return dt.date.fromisoformat(value) if ISO_DATE.fullmatch(value) else None
    except ValueError:
        return None


@dataclass(frozen=True)
class Filters:
    team: str = "Hepsi"
    agents: tuple = ()
    statuses: tuple = ()
    range: str = "sprint"
    start: Optional[dt.date] = None
    end: Optional[dt.date] = None

    def select(self, issues, agents, timezone, today):
        selected_agents = {
            agent for agent in self.agents if agent in agents
            and (self.team == "Hepsi" or team_of(agents[agent]["name"]) == self.team)
        }
        start, end = self.start, self.end
        if self.range in {"today", "7d"}:
            start = today - dt.timedelta(days=6 if self.range == "7d" else 0)
            end = today

        def matches(issue):
            owner = issue.get("assigneeAgentId")
            team = team_of(agents.get(owner, {}).get("name", ""))
            created = ts(issue.get("createdAt"))
            return (
                (self.team == "Hepsi" or team == self.team)
                and (not selected_agents or owner in selected_agents)
                and (not self.statuses or issue["status"] in self.statuses)
                and (start is None or created is not None and start <= created.astimezone(timezone).date() <= end)
            )

        return [issue for issue in issues if matches(issue)]


def parse_filters(query):
    values = parse_qs(query)

    def first(key):
        return values.get(key, [""])[0]

    def many(key, valid):
        return tuple(dict.fromkeys(value for value in first(key).split(",") if valid(value)))

    team = first("team")
    team = TEAMS.get(team, team if team in TEAMS.values() else "Hepsi")
    period = first("range")
    start, end = date_value(first("from")), date_value(first("to"))
    if period == "custom" and start and end and start <= end:
        pass
    elif period in {"today", "7d"}:
        start = end = None
    else:
        period = "sprint"
        start = end = None
    return Filters(team, many("agent", AGENT_ID.fullmatch), many("status", STATUSES.__contains__), period, start, end)
