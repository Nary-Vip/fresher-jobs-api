from typing import Optional

from fastapi import FastAPI, Query
from fastapi.responses import RedirectResponse

from jobfeed.feed import load, search

JOBS = load()

app = FastAPI(
    title="Fresher's Job Feed",
    version="0.0.1",
    description="Cleaned, deduplicated job posts for freshers.",
)


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/docs")


@app.get("/jobs")
def list_jobs(
    city: Optional[str] = Query(None, description="City in any common spelling, e.g. Pune, bangalore, Gurgaon"),
    q: Optional[str] = Query(None, description="Case-insensitive text to match in the job title, e.g. analyst"),
    fresher_only: bool = Query(True, description="Only posts open to 0-1 years of experience"),
):
    results = search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
    return {"count": len(results), "jobs": results}
