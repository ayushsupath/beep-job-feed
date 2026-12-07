1. Broke: `normalize_city` looked up aliases case-sensitively ("Bangalore"/"PUNE" missed); `min_years` took the LAST number, so "0-2 yrs" counted as 2 and "1-3 years" as 3, which dropped freshers.
2. Broke: `dedupe` compared company/title/city as-is, so "DATA ANALYST"/"pune" and `?utm_source=feed` copies slipped through.
3. Changed: alias lookup is lowercased; `min_years` uses `min()`; dedupe key is casefolded company+title+normalized city, and URLs with tracking params (utm_*, gclid, fbclid) stripped also count as duplicates.
4. Found beyond the 3 tests: `fresher_feed` deduped BEFORE filtering, so a senior post with the same company+title+city knocked out the fresher one (12 fresher posts lost). Now it filters first: 164 -> 176 posts.
5. Added `search()` (city aliases + case ignored, title substring, newest first, `id` as tie-break) and FastAPI `GET /jobs?city=&q=&fresher_only=`.
6. Added `pytest.ini` (`pythonpath = .`) because plain `pytest -q` couldn't import `jobfeed`. Tests in `tests/test_feed.py` are untouched; the new tests are in `tests/test_search.py`.
7. Not fixed / data doubts: 17 "Senior ..." titles are marked "Fresher" (I trusted the experience field); "Navi Mumbai" -> "Mumbai" alias kept even though they're separate cities; dedupe keeps the first copy, not the newest.
8. Threw away: fuzzy title matching and a database. Both felt like overkill for 325 rows held in memory.
9. Live: https://beep-job-feed-b5je.onrender.com/jobs?city=Pune&q=analyst (docs at /docs; free tier, first request after idle can take ~50s).
