"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
TRACKING_PARAMS = {"gclid", "fbclid"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join(city.split())  # trim + collapse inner spaces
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
    """URL without tracking params (utm_*, gclid, ...), fragment or trailing slash."""
    p = urlsplit(url.strip())
    q = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
         if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS]
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), urlencode(q), ""))

def _key(job):
    return (job["company"].strip().casefold(), job["title"].strip().casefold(), normalize_city(job["city"]))

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city, ignoring case,
    or the same URL once tracking params are stripped). Keeps the first copy."""
    seen_keys, seen_urls, out = set(), set(), []
    for j in jobs:
        k = _key(j)
        u = canonical_url(j["url"]) if j.get("url") else None
        if k in seen_keys or (u and u in seen_urls):
            continue
        seen_keys.add(k)
        if u:
            seen_urls.add(u)
        out.append(j)
    return out

def fresher_feed(jobs):
    # Filter BEFORE dedupe: otherwise a senior post with the same company+title+city
    # that appears first knocks out the fresher post.
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe([j for j in jobs if is_fresher(j)])]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city (aliases/case ignored) and a title substring (case ignored).
    Returns cleaned, de-duplicated posts, newest first."""
    pool = fresher_feed(jobs) if fresher_only else [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and city.strip():
        want = normalize_city(city)
        pool = [j for j in pool if j["city"] == want]
    if role_contains and role_contains.strip():
        q = role_contains.strip().casefold()
        pool = [j for j in pool if q in j["title"].casefold()]
    # ISO dates sort correctly as strings; id breaks ties so output is stable.
    return sorted(pool, key=lambda j: (j["posted_on"], j["id"]), reverse=True)
