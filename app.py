from datetime import date
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from jobfeed.feed import load, search

JOBS = load()
STATIC_DIR = Path(__file__).resolve().parent / "static"


class Job(BaseModel):
    id: str
    title: str
    company: str
    city: str
    experience: str
    posted_on: date
    url: str


class JobsResponse(BaseModel):
    count: int
    jobs: List[Job]


app = FastAPI(
    title="Fresher's Job Feed",
    version="0.0.1",
    description="Cleaned, deduplicated job posts for freshers.",
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
@app.head("/", include_in_schema=False)
def root():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return FileResponse(STATIC_DIR / "favicon.svg", media_type="image/svg+xml")


@app.get("/jobs", response_model=JobsResponse)
@app.head("/jobs", include_in_schema=False)
def list_jobs(
    city: Optional[str] = Query(None, description="City in any common spelling, e.g. Pune, bangalore, Gurgaon"),
    q: Optional[str] = Query(None, description="Case-insensitive text to match in the job title, e.g. analyst"),
    fresher_only: bool = Query(True, description="Only posts open to 0-1 years of experience"),
):
    results = search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
    return {"count": len(results), "jobs": results}
