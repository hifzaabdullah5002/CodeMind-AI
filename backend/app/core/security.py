"""Password hashing, JWT issuance/verification, and the auth dependency
that protected routes use to get the current user."""

import threading
import time

import bcrypt
import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core import database
from app.core.config import JWT_ALGORITHM, JWT_EXPIRE_MINUTES, JWT_SECRET


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def create_access_token(user_id: int, username: str, expires_minutes: int | None = None) -> str:
    minutes = JWT_EXPIRE_MINUTES if expires_minutes is None else expires_minutes
    payload = {
        "sub": str(user_id),
        "username": username,
        "exp": int(time.time()) + minutes * 60,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


# auto_error=False so a missing header falls through to our own 401 below,
# instead of FastAPI's default 403 -- every auth failure (missing, malformed,
# expired, deleted user) should look the same to a client: "not authenticated".
_bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
) -> dict:
    unauthorized = HTTPException(
        status.HTTP_401_UNAUTHORIZED,
        "Not authenticated",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized

    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError:
        raise unauthorized

    user = database.get_user_by_id(int(payload["sub"]))
    if user is None:
        raise unauthorized
    return user


# ---- minimal in-memory rate limiting for auth endpoints -----------------
# Best-effort brute-force throttle for a single-process local app -- not a
# distributed/production rate limiter. Generous enough not to trip during
# our own repeated smoke-test runs against localhost.

_attempts: dict[str, list[float]] = {}
_attempts_lock = threading.Lock()


def rate_limiter(scope: str, max_attempts: int = 20, window_seconds: int = 60):
    def _dependency(request: Request):
        client_host = request.client.host if request.client else "unknown"
        key = f"{scope}:{client_host}"
        now = time.monotonic()
        with _attempts_lock:
            recent = [t for t in _attempts.get(key, []) if now - t < window_seconds]
            if len(recent) >= max_attempts:
                raise HTTPException(
                    status.HTTP_429_TOO_MANY_REQUESTS,
                    "Too many attempts. Please wait a minute and try again.",
                )
            recent.append(now)
            _attempts[key] = recent

    return _dependency
