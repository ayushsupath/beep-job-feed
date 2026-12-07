# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.

## Run
```bash
pip install -r requirements.txt
pytest -q                      # 9 tests pass
uvicorn app:app --reload       # http://127.0.0.1:8000/jobs?city=Pune&q=analyst
```

## API
`GET /jobs` returns a JSON list sorted newest first.

| param | meaning |
|---|---|
| `city` | city name; aliases and case are ignored (`bangalore` -> Bengaluru) |
| `q` | text the job title must contain (case ignored) |
| `fresher_only` | default `true`; set `false` to include every experience level |

Interactive docs are at `/docs`. See `NOTES.md` for what broke and what changed.
