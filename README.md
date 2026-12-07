# fresher-jobs-api

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed, and `app.py` serves it over HTTP with FastAPI.

**Live:** https://fresher-jobs-api.vercel.app ([API docs](https://fresher-jobs-api.vercel.app/docs), [example query](https://fresher-jobs-api.vercel.app/jobs?city=Pune&q=analyst))

## Setup

Python 3.10+.

```bash
pip install -r requirements-dev.txt   # app + test tools
pytest -q
```

## Run the API

```bash
uvicorn app:app --reload
```

- Page: http://127.0.0.1:8000/ (mobile-first fresher feed with a city filter and role search, built on `/jobs`)
- API docs: http://127.0.0.1:8000/docs
- Example: http://127.0.0.1:8000/jobs?city=Pune&q=analyst

## `GET /jobs`

| Param | Default | Meaning |
|---|---|---|
| `city` | none | Any common spelling: `bangalore`, `Bengaluru`, `Gurgaon`, `PUNE` |
| `q` | none | Case-insensitive text in the job title |
| `fresher_only` | `true` | Only posts that accept 0-1 years of experience |

Results are newest first; same-day posts are ordered by id.

```json
{
  "count": 1,
  "jobs": [
    {"id": "J156", "title": "Data Analyst", "company": "Acme Labs", "city": "Pune",
     "experience": "0-2 yrs", "posted_on": "2026-11-13", "url": "https://jobs.example.com/156"}
  ]
}
```

## How the feed is cleaned

- **Fresher:** the lowest number of years a post accepts is 0 or 1 (`0-2 yrs` counts; `Fresher`, `Internship` count as 0).
- **City:** aliases match in any case (`Bangalore` -> `Bengaluru`, `Gurgaon` -> `Gurugram`).
- **Duplicates:** the same link once `utm_*` tracking params are removed; posts without a link fall back to company + title + city, ignoring case.
- Freshers are filtered before duplicates are removed, so a senior post can't hide a fresher one.

## Layout

```
jobfeed/feed.py   load, normalize_city, min_years, is_fresher, dedupe, fresher_feed, search
app.py            FastAPI app (GET /jobs, serves the page at /)
static/           the page: index.html, style.css, app.js (plain HTML/CSS/JS)
data/jobs.json    325 fictional job posts
tests/            starter tests + tests for the fixes, search and the API
```

## Deployment

Deployed on Vercel, which picks up `app.py` automatically, so there's no config. Pushing to `main` redeploys.

See `ISSUE.md` for the original brief and `NOTES.md` for what broke and what changed.
