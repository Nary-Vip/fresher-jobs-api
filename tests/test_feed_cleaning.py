from jobfeed.feed import canonical_url, dedupe, fresher_feed, load


def job(id, title="Backend Engineer", company="Orbit Retail", city="Delhi", experience="Fresher", url=None):
    j = {"id": id, "title": title, "company": company, "city": city, "experience": experience}
    if url is not None:
        j["url"] = url
    return j


def test_canonical_url_drops_tracking_params_only():
    assert canonical_url("https://jobs.example.com/7?utm_source=feed&utm_medium=x") == "https://jobs.example.com/7"
    assert canonical_url("https://x/1?page=2&utm_source=feed#top") == "https://x/1?page=2"


def test_dedupe_keeps_different_posts_with_same_company_title_city():
    a = job("A", url="https://x/65", experience="5+ years")
    b = job("B", url="https://x/110")
    assert len(dedupe([a, b])) == 2


def test_dedupe_falls_back_to_company_title_city_without_url():
    a = job("A", title="Data Analyst", city="Pune")
    b = job("B", title="DATA ANALYST", city="PUNE")
    assert len(dedupe([a, b])) == 1


def test_senior_twin_does_not_hide_fresher_post():
    senior = job("A", experience="5+ years")
    fresher = job("B", experience="Fresher")
    assert [j["id"] for j in fresher_feed([senior, fresher])] == ["B"]


def test_fresher_feed_on_real_data():
    feed = fresher_feed(load())
    assert len({canonical_url(j["url"]) for j in feed}) == len(feed)
    assert not any("utm_" in j["url"] for j in feed)
    assert {j["city"] for j in feed} <= {"Bengaluru", "Gurugram", "Hyderabad", "Mumbai", "New Delhi", "Pune", "Remote"}
