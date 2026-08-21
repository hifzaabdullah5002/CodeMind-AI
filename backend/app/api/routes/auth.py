from fastapi import APIRouter, Depends, HTTPException

from app.core import database
from app.core.security import (
    create_access_token,
    get_current_user,
    hash_password,
    rate_limiter,
    verify_password,
)
from app.schemas.schemas import LoginRequest, SignupRequest, TokenResponse, UserResponse

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/signup", response_model=TokenResponse)
async def signup(request: SignupRequest, _limit=Depends(rate_limiter("signup"))):
    if database.get_user_by_username(request.username) or database.get_user_by_email(request.email):
        raise HTTPException(409, "Username or email is already registered")

    user_id = database.create_user(request.username, request.email, hash_password(request.password))
    user = database.get_user_by_id(user_id)
    # auto-login on signup -- one less step for a new user to get started
    token = create_access_token(user_id, request.username)
    return TokenResponse(access_token=token, user=UserResponse(**user))


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest, _limit=Depends(rate_limiter("login"))):
    row = database.get_user_row_with_hash(request.username_or_email)
    # Same generic message either way -- doesn't reveal whether the
    # username/email exists at all.
    if row is None or not verify_password(request.password, row["password_hash"]):
        raise HTTPException(401, "Invalid username/email or password")

    token = create_access_token(row["id"], row["username"])
    user = UserResponse(id=row["id"], username=row["username"], email=row["email"], created_at=row["created_at"])
    return TokenResponse(access_token=token, user=user)


@router.get("/me", response_model=UserResponse)
async def me(current_user: dict = Depends(get_current_user)):
    return UserResponse(**current_user)


@router.post("/logout")
async def logout(current_user: dict = Depends(get_current_user)):
    # JWTs are stateless here -- there's no server-side session or blocklist
    # to clear, so "logout" is really the client discarding its token. This
    # endpoint exists so the frontend has one authenticated call to confirm
    # the token was valid at the moment of logout.
    return {"message": "Logged out"}
