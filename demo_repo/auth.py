"""Handles user authentication: login, logout, and session token checks."""

import hashlib
import secrets

_active_sessions = {}


def login(username: str, password: str) -> str | None:
    user = find_user_by_username(username)
    if user is None:
        return None
    if not verify_password(password, user["password_hash"]):
        return None
    token = secrets.token_hex(16)
    _active_sessions[token] = username
    return token


def logout(token: str) -> None:
    _active_sessions.pop(token, None)


def verify_password(raw_password: str, stored_hash: str) -> bool:
    return hashlib.sha256(raw_password.encode()).hexdigest() == stored_hash


def is_authenticated(token: str) -> bool:
    return token in _active_sessions


def find_user_by_username(username: str) -> dict | None:
    from database import query_user_table
    return query_user_table(username)
