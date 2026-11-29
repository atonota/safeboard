# Board filter address contract

| Key | Values | Default |
| --- | --- | --- |
| `team` | `team-a`, `team-b`, `team-safe`, `other` | All teams |
| `agent` | Comma-separated Paperclip agent IDs | All agents |
| `status` | Comma-separated `backlog`, `todo`, `in_progress`, `in_review`, `blocked`, `done`, `cancelled` | All statuses |
| `range` | `today`, `7d`, `sprint`, `custom` | Current sprint view |
| `from`, `to` | Valid calendar dates in `YYYY-MM-DD`, used together for `custom` | Omitted |

Clients omit default values. Invalid values fall back to defaults. A custom range requires two ordered dates. Both endpoints of a date range are inclusive. The board data endpoint applies explicit dates to issue creation dates in server local time. With the default range, the overview retains the existing windows of its individual metrics.

`/api/data` accepts all six keys. `/api/burndown` uses only `team` and keeps the sprint calendar. Both endpoints accept legacy team labels for existing clients. Existing machine and GitHub metrics have no Paperclip issue filters.

The overview also uses `sort` and `q` for the workload list. These keys are specific to the browser view. Address updates preserve unrelated keys such as `lang`.
