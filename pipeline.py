"""
Full pipeline: Scout → Evaluator → Dashboard sync
Run with: uv run python pipeline.py
"""
from crew import JobScoutCrew
from evaluator import JobEvaluatorCrew
from dotenv import load_dotenv
import json
import os
import shutil
from datetime import datetime

load_dotenv()

DASHBOARD_SRC = "dashboard/src"


def sync_dashboard():
    """Copy output JSONs to dashboard/src so the UI stays up to date."""
    if not os.path.isdir(DASHBOARD_SRC):
        print("  ⚠  dashboard/src not found — skipping sync")
        return
    for fname in ("jobs_output.json", "jobs_evaluated.json"):
        if os.path.exists(fname):
            shutil.copy(fname, os.path.join(DASHBOARD_SRC, fname))
            print(f"  ✓  Synced {fname} → {DASHBOARD_SRC}/")


def run_scout() -> list[dict]:
    print("\n" + "─" * 60)
    print("  STEP 1 — Scout: searching for jobs")
    print("─" * 60)

    JobScoutCrew().crew().kickoff(inputs={
        "search_date": datetime.now().strftime("%Y-%m-%d"),
    })

    with open("jobs_output.json", encoding="utf-8") as f:
        data = json.load(f)

    jobs = data.get("jobs", [])
    print(f"\n  ✓  Found {len(jobs)} jobs → jobs_output.json")
    return jobs


def run_evaluator(jobs: list[dict]) -> None:
    print("\n" + "─" * 60)
    print("  STEP 2 — Evaluator: scoring jobs against profile")
    print("─" * 60)

    if not os.path.exists("profile.json"):
        print("  ✗  profile.json not found — skipping evaluation")
        return

    with open("profile.json", encoding="utf-8") as f:
        profile = json.load(f)

    print(f"  Candidate: {profile['name']}")
    print(f"  Jobs to evaluate: {len(jobs)}\n")

    JobEvaluatorCrew().crew(jobs=jobs, profile=profile).kickoff()

    with open("jobs_evaluated.json", encoding="utf-8") as f:
        result = json.load(f)

    s = result.get("summary", {})
    print(f"\n  ✓  Evaluation complete → jobs_evaluated.json")
    print(f"     Apply: {s.get('apply', 0)}  |  Consider: {s.get('consider', 0)}  |  Discard: {s.get('discard', 0)}  |  Avg score: {s.get('avg_score', '-')}/10")


def run():
    print("\n🚀 Job Scout Pipeline starting...\n")

    jobs = run_scout()
    run_evaluator(jobs)

    print("\n" + "─" * 60)
    print("  STEP 3 — Syncing dashboard")
    print("─" * 60)
    sync_dashboard()

    print("\n✅ Pipeline complete. Open the dashboard to see results.")
    print("   cd dashboard && npm run dev\n")


if __name__ == "__main__":
    run()
