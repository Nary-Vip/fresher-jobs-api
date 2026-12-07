from jobfeed.feed import search, load


def test_filters_by_city_in_any_spelling(make_job):
    jobs = [make_job("A", city="bangalore"), make_job("B", city="Bengaluru"), make_job("C", city="Pune")]
    assert {j["id"] for j in search(jobs, city="BANGALORE")} == {"A", "B"}


def test_role_contains_is_case_insensitive_on_title(make_job):
    jobs = [make_job("A", title="Data Analyst"), make_job("B", title="Backend Engineer")]
    assert [j["id"] for j in search(jobs, role_contains="ANALYST")] == ["A"]


def test_newest_first(make_job):
    jobs = [make_job("A", posted_on="2026-11-02"), make_job("B", posted_on="2026-11-20"), make_job("C", posted_on="2026-11-11")]
    assert [j["id"] for j in search(jobs)] == ["B", "C", "A"]


def test_same_day_posts_have_a_stable_order(make_job):
    jobs = [make_job("J002", posted_on="2026-11-05"), make_job("J010", posted_on="2026-11-05"),
            make_job("J001", posted_on="2026-11-09")]
    order = [j["id"] for j in search(jobs)]
    assert order == ["J001", "J010", "J002"]
    assert [j["id"] for j in search(list(reversed(jobs)))] == order


def test_fresher_only_toggle(make_job):
    jobs = [make_job("A"), make_job("B", experience="5+ years")]
    assert [j["id"] for j in search(jobs)] == ["A"]
    assert {j["id"] for j in search(jobs, fresher_only=False)} == {"A", "B"}


def test_no_filters_and_blank_filters_return_whole_feed(make_job):
    jobs = [make_job("A"), make_job("B", city="Remote")]
    assert len(search(jobs)) == len(search(jobs, city="  ", role_contains="")) == 2


def test_deduped_even_when_not_fresher_only(make_job):
    jobs = [make_job("A", experience="5+ years", url="https://x/1"),
            make_job("B", experience="5+ years", url="https://x/1?utm_source=feed")]
    assert len(search(jobs, fresher_only=False)) == 1


def test_pune_analyst_on_real_data():
    results = search(load(), city="Pune", role_contains="analyst")
    assert results and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in results)
    dates = [j["posted_on"] for j in results]
    assert dates == sorted(dates, reverse=True)
