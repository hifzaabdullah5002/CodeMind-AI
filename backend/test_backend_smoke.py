"""
Manual smoke test against a running backend: signs up/logs in a throwaway
user, uploads the demo repo, asks a few of the example questions from the
spec, classifies a couple of error messages, and checks the dashboard
reflects it all. Not pytest -- just a quick end-to-end sanity script to run
once against `uvicorn app.main:app`.

    python test_backend_smoke.py
"""

import sys
import time
from pathlib import Path

import requests

BASE_URL = "http://127.0.0.1:8000"
DEMO_ZIP = Path(__file__).resolve().parents[1] / "demo_repo.zip"

FAILURES = []


def check(label, condition):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {label}")
    if not condition:
        FAILURES.append(label)


def main():
    # every route below now requires auth -- sign up a throwaway user first
    # and attach its token to every request, exactly as the Flutter app does
    username = f"smoketest_{int(time.time())}"
    resp = requests.post(
        f"{BASE_URL}/api/auth/signup",
        json={"username": username, "email": f"{username}@example.com", "password": "password123"},
    )
    check("signup returns 200", resp.status_code == 200)
    token = resp.json()["access_token"]
    auth = {"Authorization": f"Bearer {token}"}

    print(f"Using demo repo: {DEMO_ZIP}")
    with open(DEMO_ZIP, "rb") as f:
        resp = requests.post(
            f"{BASE_URL}/api/repository/upload",
            files={"file": ("demo_repo.zip", f, "application/zip")},
            headers=auth,
        )
    check("upload repo returns 200", resp.status_code == 200)
    repo = resp.json()
    print(repo)
    check("repo has chunks indexed", repo.get("chunk_count", 0) > 0)
    repo_id = repo["repo_id"]

    questions = [
        "Where is the login function?",
        "How does authentication work?",
        "Which file contains API calls?",
        "Where is the database connection implemented?",
    ]
    for q in questions:
        resp = requests.post(
            f"{BASE_URL}/api/chat/query", json={"repo_id": repo_id, "question": q}, headers=auth
        )
        check(f"chat query 200: '{q}'", resp.status_code == 200)
        matches = resp.json().get("matches", [])
        check(f"chat query returns matches: '{q}'", len(matches) > 0)
        if matches:
            print(f"   top match: {matches[0]['file_path']} (similarity={matches[0]['similarity']})")

    error_messages = [
        "Execution failed for task ':app:compileDebugKotlin'.",
        "fatal: refusing to merge unrelated histories",
        "AttributeError: 'NoneType' object has no attribute 'get'",
    ]
    for msg in error_messages:
        resp = requests.post(f"{BASE_URL}/api/classifier/predict", json={"message": msg}, headers=auth)
        check(f"classify 200: '{msg[:40]}...'", resp.status_code == 200)
        result = resp.json()
        print(f"   -> {result.get('predicted_category')} ({result.get('confidence')})")

    resp = requests.get(f"{BASE_URL}/api/dashboard", headers=auth)
    check("dashboard returns 200", resp.status_code == 200)
    stats = resp.json()
    print(stats)
    check("dashboard shows >=1 repo analyzed", stats["repositories_analyzed"] >= 1)
    check("dashboard shows >=1 question asked", stats["questions_asked"] >= len(questions))
    check("dashboard shows >=1 error classified", stats["errors_classified"] >= len(error_messages))

    print(f"\n{len(FAILURES)} failure(s)" if FAILURES else "\nAll checks passed.")
    sys.exit(1 if FAILURES else 0)


if __name__ == "__main__":
    main()
