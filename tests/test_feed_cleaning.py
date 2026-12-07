from jobfeed.feed import canonical_url, dedupe, fresher_feed, is_fresher, load, normalize_city


def test_canonical_url_drops_tracking_params_only():
    assert canonical_url("https://jobs.example.com/7?utm_source=feed&utm_medium=x") == "https://jobs.example.com/7"
    assert canonical_url("https://x/1?page=2&utm_source=feed#top") == "https://x/1?page=2"


def test_dedupe_keeps_different_posts_with_same_company_title_city(make_job):
    a = make_job("A", url="https://x/65", experience="5+ years")
    b = make_job("B", url="https://x/110")
    assert len(dedupe([a, b])) == 2


def test_dedupe_falls_back_to_company_title_city_without_url(make_job):
    a = make_job("A", url=None)
    b = make_job("B", title="DATA ANALYST", city="PUNE", url=None)
    assert len(dedupe([a, b])) == 1


def test_senior_twin_does_not_hide_fresher_post(make_job):
    senior = make_job("A", experience="5+ years", url=None)
    fresher = make_job("B", url=None)
    assert [j["id"] for j in fresher_feed([senior, fresher])] == ["B"]


def test_fresher_feed_on_real_data():
    feed = fresher_feed(load())
    assert len({canonical_url(j["url"]) for j in feed}) == len(feed)
    assert not any("utm_" in j["url"] for j in feed)
    assert all(is_fresher(j) and normalize_city(j["city"]) == j["city"] for j in feed)
