"""
Manual smoke test for the auth system against a running backend. Not
pytest -- same plain-script style as test_backend_smoke.py, run once
against a live `uvicorn app.main:app`.

Covers: signup, duplicate signup rejection, login (correct/wrong password),
authenticated vs unauthenticated requests, malformed/expired tokens,
logout, and the IDOR case -- one user must never be able to read or query
another user's repositories/history/predictions.

    python test_auth_smoke.py
"""

import io
import sys
import time
import zipfile

import requests

sys.path.insert(0, ".")
from app.core.security import create_access_token  # noqa: E402 -- must run from backend/

BASE_URL = "http://127.0.0.1:8000"
FAILURES = []


def check(label, condition):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {label}")
    if not condition:
        FAILURES.append(label)


def signup(username, password="password123"):
    resp = requests.post(
        f"{BASE_URL}/api/auth/signup",
        json={"username": username, "email": f"{username}@example.com", "password": password},
    )
    return resp


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def make_tiny_zip() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("main.py", "def login(user):\n    return f'hello {user}'\n")
    return buf.getvalue()


def main():
    run_id = int(time.time())
    user_a = f"authtest_a_{run_id}"
    user_b = f"authtest_b_{run_id}"

    # 1. signup
    resp = signup(user_a)
    check("signup returns 200", resp.status_code == 200)
    body = resp.text
    check("signup response contains no password/hash field", "password" not in body.lower())
    token_a = resp.json()["access_token"]

    # 2. duplicate signup rejected
    resp = signup(user_a)
    check("duplicate signup returns 409", resp.status_code == 409)

    # 3. login success
    resp = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"username_or_email": user_a, "password": "password123"},
    )
    check("login with correct password returns 200", resp.status_code == 200)
    check("login response contains no password/hash field", "password_hash" not in resp.text)

    # 4. login wrong password rejected
    resp = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"username_or_email": user_a, "password": "wrong-password"},
    )
    check("login with wrong password returns 401", resp.status_code == 401)

    # 5. authenticated /me works
    resp = requests.get(f"{BASE_URL}/api/auth/me", headers=auth_header(token_a))
    check("GET /me with valid token returns 200", resp.status_code == 200)
    check("GET /me returns correct username", resp.json().get("username") == user_a)

    # 6. unauthenticated request rejected
    resp = requests.get(f"{BASE_URL}/api/auth/me")
    check("GET /me with no token returns 401", resp.status_code == 401)

    # 7. malformed token rejected
    resp = requests.get(f"{BASE_URL}/api/auth/me", headers=auth_header("not-a-real-token"))
    check("GET /me with malformed token returns 401", resp.status_code == 401)

    # 8. expired token rejected
    expired_token = create_access_token(1, user_a, expires_minutes=-1)
    resp = requests.get(f"{BASE_URL}/api/auth/me", headers=auth_header(expired_token))
    check("GET /me with expired token returns 401", resp.status_code == 401)

    # 9. logout
    resp = requests.post(f"{BASE_URL}/api/auth/logout", headers=auth_header(token_a))
    check("logout with valid token returns 200", resp.status_code == 200)

    # 10. IDOR: user B must not see/query user A's data
    resp = signup(user_b)
    check("second signup (user B) returns 200", resp.status_code == 200)
    token_b = resp.json()["access_token"]

    resp = requests.post(
        f"{BASE_URL}/api/repository/upload",
        files={"file": ("tiny_repo.zip", make_tiny_zip(), "application/zip")},
        headers=auth_header(token_a),
    )
    check("user A repo upload returns 200", resp.status_code == 200)
    repo_id_a = resp.json()["repo_id"]

    resp = requests.post(
        f"{BASE_URL}/api/chat/query",
        json={"repo_id": repo_id_a, "question": "where is login"},
        headers=auth_header(token_a),
    )
    check("user A can query own repo (200)", resp.status_code == 200)

    resp = requests.post(
        f"{BASE_URL}/api/classifier/predict",
        json={"message": "fatal: refusing to merge unrelated histories"},
        headers=auth_header(token_a),
    )
    check("user A classify returns 200", resp.status_code == 200)

    resp = requests.post(
        f"{BASE_URL}/api/chat/query",
        json={"repo_id": repo_id_a, "question": "where is login"},
        headers=auth_header(token_b),
    )
    check("user B querying user A's repo returns 404 (IDOR blocked)", resp.status_code == 404)

    resp = requests.get(f"{BASE_URL}/api/history/repositories", headers=auth_header(token_b))
    check("user B repo history returns 200", resp.status_code == 200)
    repo_ids_seen = [r["repo_id"] for r in resp.json()]
    check("user B repo history does not contain user A's repo", repo_id_a not in repo_ids_seen)

    resp = requests.get(f"{BASE_URL}/api/history/predictions", headers=auth_header(token_b))
    check("user B prediction history returns 200", resp.status_code == 200)
    check("user B prediction history is empty (no cross-user leakage)", resp.json() == [])

    resp = requests.get(f"{BASE_URL}/api/dashboard", headers=auth_header(token_b))
    check("user B dashboard returns 200", resp.status_code == 200)
    stats = resp.json()
    check("user B dashboard shows 0 repositories analyzed", stats["repositories_analyzed"] == 0)
    check("user B dashboard shows 0 questions asked", stats["questions_asked"] == 0)
    check("user B dashboard shows 0 errors classified", stats["errors_classified"] == 0)

    print(f"\n{len(FAILURES)} failure(s)" if FAILURES else "\nAll checks passed.")
    sys.exit(1 if FAILURES else 0)


if __name__ == "__main__":
    main()
