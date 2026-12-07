import pytest

_AUTO = object()


@pytest.fixture
def make_job():
    """Build a job post for tests. Any field can be overridden; url=None leaves the link out."""
    def _make(id, url=_AUTO, **fields):
        job = {"id": id, "title": "Data Analyst", "company": "Acme Labs", "city": "Pune",
               "experience": "Fresher", "posted_on": "2026-11-10", **fields}
        if url is _AUTO:
            url = f"https://jobs.example.com/{id}"
        if url is not None:
            job["url"] = url
        return job
    return _make
