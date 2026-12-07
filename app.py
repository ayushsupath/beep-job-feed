"""HTTP API for the job feed.  Run:  uvicorn app:app --reload
GET /jobs?city=Pune&q=analyst  ->  JSON list of fresher posts, newest first."""
from pathlib import Path
from fastapi import FastAPI, Query
from jobfeed.feed import load, search

DATA = Path(__file__).parent / "data" / "jobs.json"
JOBS = load(DATA)  # 325 posts, loaded once at startup

app = FastAPI(title="Fresher job feed")

@app.get("/jobs")
def get_jobs(
    city: str | None = Query(None, description="City; aliases like 'bangalore' work"),
    q: str | None = Query(None, description="Text the job title must contain"),
    fresher_only: bool = Query(True, description="Set false to include all experience levels"),
):
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)

@app.get("/")
def root():
    return {"try": "/jobs?city=Pune&q=analyst", "docs": "/docs"}
