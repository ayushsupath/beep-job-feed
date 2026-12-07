from pathlib import Path
from fastapi.testclient import TestClient
from jobfeed.feed import load, search, fresher_feed, is_fresher
from app import app

JOBS = load(Path(__file__).parent.parent / "data" / "jobs.json")
client = TestClient(app)

def test_search_city_alias_and_case():
    res = search(JOBS, city="bangalore")
    assert res and all(j["city"] == "Bengaluru" for j in res)
    assert search(JOBS, city="PUNE") == search(JOBS, city="pune")

def test_search_role_contains_ignores_case():
    res = search(JOBS, role_contains="ANALYST")
    assert res and all("analyst" in j["title"].lower() for j in res)

def test_search_newest_first_and_fresher_only():
    res = search(JOBS)
    dates = [j["posted_on"] for j in res]
    assert dates == sorted(dates, reverse=True)
    assert all(is_fresher(j) for j in res)
    assert len(search(JOBS, fresher_only=False)) > len(res)

def test_fresher_post_not_lost_to_senior_duplicate():
    senior = {"id": "A", "company": "X", "title": "Dev", "city": "Pune", "experience": "5+ years", "posted_on": "2026-11-01", "url": "https://x/a"}
    fresher = {"id": "B", "company": "X", "title": "Dev", "city": "pune", "experience": "Fresher", "posted_on": "2026-11-02", "url": "https://x/b"}
    assert [j["id"] for j in fresher_feed([senior, fresher])] == ["B"]

def test_no_match_returns_empty_list():
    assert search(JOBS, city="Atlantis") == []

def test_api_endpoint():
    r = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert r.status_code == 200
    body = r.json()
    assert body == search(JOBS, city="Pune", role_contains="analyst")
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in body)
