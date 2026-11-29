"""Evaluate the umbrella run rule for complete UTC days."""
from datetime import timezone
from math import isfinite

from safeboard.umbrella_runs import rounded_rate_percent

RULE_KEY = "umbrella_overrun"
THRESHOLD_SET = "eşik ayarlı"
THRESHOLD_UNSET = "eşik ayarlanmadı"


def evaluate_umbrella_overrun(metrics, thresholds, now, first_full_day):
    """Evaluate metrics using the rule settings, an aware datetime and an ISO day."""
    thresholds = thresholds or {}
    runs_over = thresholds.get("runsPerDayOver")
    rate_under = thresholds.get("newResultRatePercentUnder")
    matches = []
    if not (_valid_threshold(runs_over) and _valid_threshold(rate_under)):
        return {
            "thresholdState": THRESHOLD_UNSET,
            "runsPerDayOver": None,
            "newResultRatePercentUnder": None,
            "matches": matches,
        }

    current_day = now.astimezone(timezone.utc).date().isoformat()
    for metric in metrics:
        for day, groups in sorted(metric["dailyGroups"].items()):
            if not first_full_day <= day < current_day:
                continue
            runs = metric["days"][day]
            if runs <= runs_over:
                continue
            rate = rounded_rate_percent(groups["newResult"], runs)
            if rate < rate_under:
                matches.append({
                    "issueId": metric["issueId"],
                    "identifier": metric["identifier"],
                    "day": day,
                    "runs": runs,
                    "ratePercent": rate,
                })

    return {
        "thresholdState": THRESHOLD_SET,
        "runsPerDayOver": runs_over,
        "newResultRatePercentUnder": rate_under,
        "matches": matches,
    }


def _valid_threshold(value):
    if type(value) is int:
        return value >= 0
    return type(value) is float and isfinite(value) and value >= 0
