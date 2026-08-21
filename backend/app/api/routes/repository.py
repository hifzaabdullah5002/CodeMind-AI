from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.core import database
from app.core.config import MAX_ZIP_SIZE_MB
from app.core.security import get_current_user
from app.schemas.schemas import RepoUploadResponse
from app.services.repo_processor import InvalidZipError, collect_chunks, extract_repo
from app.services.vector_store import index_chunks

router = APIRouter(prefix="/api/repository", tags=["repository"])


@router.post("/upload", response_model=RepoUploadResponse)
async def upload_repository(file: UploadFile = File(...), current_user: dict = Depends(get_current_user)):
    if not file.filename.lower().endswith(".zip"):
        raise HTTPException(400, "Only .zip files are accepted")

    contents = await file.read()
    if len(contents) > MAX_ZIP_SIZE_MB * 1024 * 1024:
        raise HTTPException(400, f"Zip exceeds the {MAX_ZIP_SIZE_MB}MB limit")

    try:
        repo_id, extract_dir = extract_repo(contents, file.filename)
    except InvalidZipError as e:
        raise HTTPException(400, str(e))

    chunks = collect_chunks(extract_dir)
    if not chunks:
        raise HTTPException(400, "No supported source files found in this zip")

    indexed = index_chunks(repo_id, chunks)
    file_count = len({c["file_path"] for c in chunks})

    database.record_repo(repo_id, current_user["id"], file.filename, file_count, indexed)

    return RepoUploadResponse(
        repo_id=repo_id, repo_name=file.filename, file_count=file_count, chunk_count=indexed
    )
