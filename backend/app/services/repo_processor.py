"""Extracts an uploaded repo ZIP and turns it into (file_path, chunk) pairs."""

import shutil
import uuid
import zipfile
from pathlib import Path

from app.core.config import (
    CODE_EXTENSIONS,
    MAX_FILE_SIZE_KB,
    MAX_FILES_PER_REPO,
    SKIP_DIR_NAMES,
    UPLOADS_DIR,
)
from app.services.chunking import chunk_file


class RepoTooLargeError(Exception):
    pass


class InvalidZipError(Exception):
    pass


def _is_skipped(path: Path) -> bool:
    return any(part in SKIP_DIR_NAMES for part in path.parts)


def extract_repo(zip_bytes: bytes, original_filename: str) -> tuple[str, Path]:
    """Extracts the ZIP to a fresh folder under storage/uploads/. Returns (repo_id, extracted_dir)."""
    repo_id = uuid.uuid4().hex[:12]
    extract_dir = UPLOADS_DIR / repo_id
    extract_dir.mkdir(parents=True, exist_ok=True)

    zip_path = extract_dir / "_upload.zip"
    zip_path.write_bytes(zip_bytes)

    try:
        with zipfile.ZipFile(zip_path) as zf:
            # zip-bomb / path-traversal guard: reject absolute paths or ".." segments
            for member in zf.namelist():
                member_path = Path(member)
                if member_path.is_absolute() or ".." in member_path.parts:
                    raise InvalidZipError(f"Unsafe path in zip: {member}")
            zf.extractall(extract_dir)
    except zipfile.BadZipFile:
        shutil.rmtree(extract_dir, ignore_errors=True)
        raise InvalidZipError(f"'{original_filename}' is not a valid zip file")
    finally:
        zip_path.unlink(missing_ok=True)

    return repo_id, extract_dir


def collect_chunks(extract_dir: Path) -> list[dict]:
    """Walks the extracted repo and returns chunk records ready for embedding."""
    all_chunks = []
    files_processed = 0

    for path in sorted(extract_dir.rglob("*")):
        if not path.is_file() or _is_skipped(path.relative_to(extract_dir)):
            continue
        if path.suffix.lower() not in CODE_EXTENSIONS:
            continue
        if path.stat().st_size > MAX_FILE_SIZE_KB * 1024:
            continue

        if files_processed >= MAX_FILES_PER_REPO:
            break

        try:
            content = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue

        relative_path = str(path.relative_to(extract_dir)).replace("\\", "/")
        for chunk in chunk_file(path.suffix.lower(), content):
            all_chunks.append({
                "file_path": relative_path,
                "file_name": path.name,
                **chunk,
            })
        files_processed += 1

    return all_chunks
