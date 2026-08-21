from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import auth, chat, classifier, history, repository
from app.core.database import init_db

app = FastAPI(
    title="CodeMind AI",
    description="Chat with a codebase via semantic search, and classify dev error messages.",
    version="1.0.0",
)

# local-only project -- Flutter dev builds run on a different port than the API,
# so CORS needs to be open for localhost during development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(repository.router)
app.include_router(chat.router)
app.include_router(classifier.router)
app.include_router(history.router)


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/")
def root():
    return {"status": "ok", "service": "CodeMind AI API", "docs": "/docs"}
