"""All Pydantic request/response models in one file -- the schema surface
here is small enough that splitting it further wouldn't help readability."""

import re

from pydantic import BaseModel, field_validator

USERNAME_RE = re.compile(r"^[a-zA-Z0-9_]{3,30}$")
# Not pydantic's EmailStr -- that requires the extra `email-validator`
# dependency for a check this app doesn't need to be RFC-perfect about.
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


class SignupRequest(BaseModel):
    username: str
    email: str
    password: str

    @field_validator("username")
    @classmethod
    def _validate_username(cls, v: str) -> str:
        if not USERNAME_RE.match(v):
            raise ValueError("Username must be 3-30 characters: letters, numbers, underscore only")
        return v

    @field_validator("email")
    @classmethod
    def _validate_email(cls, v: str) -> str:
        if not EMAIL_RE.match(v):
            raise ValueError("Invalid email address")
        return v.lower()

    @field_validator("password")
    @classmethod
    def _validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


class LoginRequest(BaseModel):
    username_or_email: str
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    created_at: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class RepoUploadResponse(BaseModel):
    repo_id: str
    repo_name: str
    file_count: int
    chunk_count: int


class ChatRequest(BaseModel):
    repo_id: str
    question: str


class ChatMatch(BaseModel):
    snippet: str
    file_path: str
    file_name: str
    start_line: int
    end_line: int
    similarity: float


class ChatResponse(BaseModel):
    question: str
    matches: list[ChatMatch]


class ErrorPredictRequest(BaseModel):
    message: str


class ErrorPredictResponse(BaseModel):
    confident: bool
    message: str
    predicted_category: str | None = None
    confidence: float | None = None
    possible_cause: str | None = None
    suggested_fix: str | None = None
    top_candidates: list[dict] | None = None
    note: str | None = None


class DashboardResponse(BaseModel):
    repositories_analyzed: int
    questions_asked: int
    errors_classified: int
    recent_activity: list[dict]
    category_breakdown: list[dict] = []
    activity_timeline: list[dict] = []
