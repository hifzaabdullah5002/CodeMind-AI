"""App-wide paths and settings, in one place so nothing hardcodes a path elsewhere."""

import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]
STORAGE_DIR = BACKEND_DIR / "storage"
UPLOADS_DIR = STORAGE_DIR / "uploads"
CHROMA_DIR = STORAGE_DIR / "chroma"
DB_PATH = STORAGE_DIR / "app.db"
ML_MODEL_PATH = BACKEND_DIR / "ml" / "models" / "best_model.joblib"

for directory in (UPLOADS_DIR, CHROMA_DIR):
    directory.mkdir(parents=True, exist_ok=True)

# upload safety limits
MAX_ZIP_SIZE_MB = 50
MAX_FILES_PER_REPO = 500
MAX_FILE_SIZE_KB = 500  # skip individual files bigger than this (generated/binary-ish)

EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

# auth -- local-only project, so a fallback secret is fine for running on your
# own machine; set the JWT_SECRET env var yourself if that ever changes
JWT_SECRET = os.environ.get("JWT_SECRET", "codemind-ai-local-dev-secret-change-me")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 60 * 24  # 24h -- local dev convenience, not tuned for production

CODE_EXTENSIONS = {
    ".py", ".dart", ".js", ".jsx", ".ts", ".tsx", ".java", ".kt", ".go", ".rb",
    ".php", ".c", ".cpp", ".h", ".hpp", ".cs", ".swift", ".rs", ".html", ".css",
    ".json", ".yaml", ".yml", ".md", ".sql",
}

SKIP_DIR_NAMES = {
    "node_modules", "build", "dist", ".git", ".dart_tool", "__pycache__",
    ".venv", "venv", ".idea", ".vscode", "android/app/build", "ios/Pods",
}
