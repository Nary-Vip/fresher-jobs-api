from fastapi.testclient import TestClient

from app import app
from jobfeed.feed import fresher_feed, is_fresher, load

client = TestClient(app)


def test_jobs_endpoint_filters_and_sorts():
    r = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert r.status_code == 200
    body = r.json()
    assert body["count"] == len(body["jobs"]) > 0
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in body["jobs"])
    dates = [j["posted_on"] for j in body["jobs"]]
    assert dates == sorted(dates, reverse=True)


def test_jobs_endpoint_without_filters_returns_fresher_feed():
    body = client.get("/jobs").json()
    assert body["count"] == len(fresher_feed(load()))
    assert all(is_fresher(j) for j in body["jobs"])


def test_fresher_only_false_returns_more():
    assert client.get("/jobs", params={"fresher_only": "false"}).json()["count"] > client.get("/jobs").json()["count"]


def test_bad_boolean_is_rejected():
    assert client.get("/jobs", params={"fresher_only": "maybe"}).status_code == 422


def test_home_page_is_served():
    r = client.get("/")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/html")
    assert 'id="city"' in r.text and 'id="search"' in r.text
    assert client.get("/static/style.css").status_code == 200
    assert client.get("/static/app.js").status_code == 200
