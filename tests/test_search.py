from jobfeed.feed import search, load


def job(id, title="Data Analyst", city="Pune", experience="Fresher", posted_on="2026-11-10", url=None):
    return {"id": id, "title": title, "company": "Acme Labs", "city": city,
            "experience": experience, "posted_on": posted_on, "url": url or f"https://x/{id}"}


def test_filters_by_city_in_any_spelling():
    jobs = [job("A", city="bangalore"), job("B", city="Bengaluru"), job("C", city="Pune")]
    assert {j["id"] for j in search(jobs, city="BANGALORE")} == {"A", "B"}


def test_role_contains_is_case_insensitive_on_title():
    jobs = [job("A", title="Data Analyst"), job("B", title="Backend Engineer")]
    assert [j["id"] for j in search(jobs, role_contains="ANALYST")] == ["A"]


def test_newest_first():
    jobs = [job("A", posted_on="2026-11-02"), job("B", posted_on="2026-11-20"), job("C", posted_on="2026-11-11")]
    assert [j["id"] for j in search(jobs)] == ["B", "C", "A"]


def test_fresher_only_toggle():
    jobs = [job("A"), job("B", experience="5+ years")]
    assert [j["id"] for j in search(jobs)] == ["A"]
    assert {j["id"] for j in search(jobs, fresher_only=False)} == {"A", "B"}


def test_no_filters_and_blank_filters_return_whole_feed():
    jobs = [job("A"), job("B", city="Remote")]
    assert len(search(jobs)) == len(search(jobs, city="  ", role_contains="")) == 2


def test_deduped_even_when_not_fresher_only():
    jobs = [job("A", experience="5+ years", url="https://x/1"),
            job("B", experience="5+ years", url="https://x/1?utm_source=feed")]
    assert len(search(jobs, fresher_only=False)) == 1


def test_pune_analyst_on_real_data():
    results = search(load(), city="Pune", role_contains="analyst")
    assert results and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in results)
    dates = [j["posted_on"] for j in results]
    assert dates == sorted(dates, reverse=True)
