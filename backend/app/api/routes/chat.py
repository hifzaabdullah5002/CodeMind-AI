from fastapi import APIRouter, Depends, HTTPException

from app.core import database
from app.core.security import get_current_user
from app.schemas.schemas import ChatRequest, ChatResponse
from app.services.vector_store import query_repo

router = APIRouter(prefix="/api/chat", tags=["chat"])

_NOT_FOUND = "No indexed repository found for this repo_id, or it has no matches"


@router.post("/query", response_model=ChatResponse)
async def chat_query(request: ChatRequest, current_user: dict = Depends(get_current_user)):
    # IDOR guard: repo_id is a short, guessable hex string, so ownership has
    # to be checked explicitly. A repo that exists but belongs to someone
    # else gets the exact same 404 as a repo that doesn't exist at all --
    # a 403 would leak that the id is real, just not yours.
    owner_id = database.get_repo_owner(request.repo_id)
    if owner_id is None or owner_id != current_user["id"]:
        raise HTTPException(404, _NOT_FOUND)

    matches = query_repo(request.repo_id, request.question)
    if not matches:
        raise HTTPException(404, _NOT_FOUND)

    database.record_chat_query(request.repo_id, current_user["id"], request.question, matches[0]["file_path"])
    return ChatResponse(question=request.question, matches=matches)
