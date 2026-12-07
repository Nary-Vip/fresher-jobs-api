# Notes

- The main bug was in `min_years`. It picked the last number, so "0-2 yrs" was read as 2 and 64 posts open to freshers never made it into the feed. The brief's own Pune + analyst example lost its only fresher match (J156) because of this.
- City aliases and dedupe were both case-sensitive, so "Bangalore", "PUNE" and the uppercase duplicate titles slipped through.
- I also found that `fresher_feed` deduped before filtering. A senior post with the same company, title and city could knock a fresher post out, so I swapped the order.
- For duplicates I went with the link (minus the utm params) instead of company + title + city. The link finds exactly the 25 copies, while the old key also merged 69 posts that were actually different. Posts without a link still fall back to company + title + city.
- Plain `pytest` couldn't import `jobfeed`, so I added a small `pytest.ini`. I also made `load()` read from the project root so it works from any folder.
- On top of the fixes: `search()` and a FastAPI `GET /jobs` endpoint, newest first, plus a small page at `/` that uses it. Posts only have a date, so same-day posts are ordered by id.
- Dropped: a more thorough URL cleaner and a fallback path lookup in `load()`. This data didn't need either, so I kept it simple.
- Left as is: 17 "Senior Software Engineer" posts in the feed are marked "Fresher" in the data, and I didn't want to start guessing from titles. I also kept the starter's alias choices (Navi Mumbai -> Mumbai, Delhi -> New Delhi).
