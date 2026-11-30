# SAFeBoard

SAFeBoard is a live delivery board for SAFe and Scrum teams. It reads work items from Paperclip and pull requests from GitHub.

It shows Program Increments, sprint burndown, flow metrics, DORA metrics, blocker escalation and the Kaizen lifecycle.

The board runs on localhost first. Deployment happens only after the product owner approves it.

## Licence

The code is released under the MIT Licence. See `LICENSE`.

## Layout

```text
backend/safeboard/      Python package (standard library only)
  collect/              Paperclip and GitHub readers, blocker collector
  probe/                ProPR and main branch CI signal rules (no network call)
  history/              snapshots and database (later work)
  pi/                   PI calendar and sprint settings
  flow/                 flow metrics: board summary and burndown
  escalation/           blocker age and escalation (later work)
  dora/                 DORA metrics (later work)
  kaizen/               Kaizen lifecycle (later work)
  web/                  HTTP server and JSON API
backend/tests/          unittest tests with fake data
frontend/               the board page, built with Vite
frontend/tests/         Playwright tests
docs/decisions/         decision records
```

## Run on localhost

1. Build the page once: `cd frontend && npm ci && npm run build`.
2. Start the backend: `cd backend && python3 -m safeboard`.
3. Open `http://127.0.0.1:3195/`.

The backend listens only on `127.0.0.1`. It reads Paperclip and GitHub. It never writes to them.

## Settings

Environment variables override the defaults:

| Variable | Default |
| --- | --- |
| `SAFEBOARD_PORT` (or `PANO_PORT`) | `3195` |
| `SAFEBOARD_PAPERCLIP_API` | `http://127.0.0.1:3100/api` |
| `SAFEBOARD_COMPANY_ID` | the Paperclip company of the MVP |
| `SAFEBOARD_PROJECT_ID` | the Paperclip project of the MVP |
| `SAFEBOARD_REPOS` | `metafrappe/backend,metafrappe/frontend` |
| `SAFEBOARD_DATA_DIR` | `~/Library/Application Support/safeboard` |
| `SAFEBOARD_STATIC_DIR` | `frontend/dist` |

Data stays outside the repository. The sprint settings file is `SAFEBOARD_DATA_DIR/sprint.json`. The repository holds no secret, no live data and no database file.

GitHub is read through your existing `gh` session. The backend keeps no token.

## Blocker collection

One collection reads the open human cards, the ProPR signals and the main branch CI. It writes one `collect_run` record to `SAFEBOARD_DATA_DIR/collect_run.jsonl`.

A collection starts in three ways. No timer starts it.

1. The routine run calls `cd backend && python3 -m safeboard.collect`.
2. The "Yenile" button sends `POST /api/collect-run`.
3. The page opening on localhost starts one collection.

`GET /api/collect-run` returns the last record. A source that cannot be read is listed under `missing` with the status `eksik`. The collection still finishes.

The repository keeps the blocker settings empty in `backend/safeboard/probe/blocker_settings.json`. Team SAFe RTE owns the threshold for a ready pull request that does not merge. Write the real values to `SAFEBOARD_DATA_DIR/blocker_settings.json`:

```json
{
  "blockerDetection": { "readyPrMergeStall": { "afterMinutes": null } },
  "propr": { "appSlug": null }
}
```

While the threshold is empty, the collector skips that signal and records a warning. A personal GitHub account cannot read which repositories a `selected` app installation covers. In that case the record carries the warning "ProPR kurulumu doğrulanamadı." and only the other two signals are used.
