"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "jobs.json"

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path=DATA_FILE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def canonical_url(url):
    """The link without utm_* tracking params or #fragment."""
    parts = urlsplit(url)
    query = "&".join(p for p in parts.query.split("&") if p and not p.startswith("utm_"))
    return urlunsplit(parts._replace(query=query, fragment=""))

def _dedupe_key(job):
    """A post's identity: its link if it has one, else company + title + city (case-insensitive)."""
    if job.get("url"):
        return canonical_url(job["url"])
    return (job["company"].strip().lower(), job["title"].strip().lower(), normalize_city(job["city"]))

def dedupe(jobs):
    """Remove the same post listed twice: same link once tracking params are dropped,
    or, for posts without a link, same company + title + city ignoring case."""
    seen, out = set(), []
    for j in jobs:
        k = _dedupe_key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe([j for j in jobs if is_fresher(j)])]
