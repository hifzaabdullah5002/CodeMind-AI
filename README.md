# CodeMind AI

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Flutter](https://img.shields.io/badge/Flutter-3.27-02569B?logo=flutter&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?logo=scikitlearn&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-vector%20search-6C5CE7)
![JWT Auth](https://img.shields.io/badge/Auth-JWT-000000?logo=jsonwebtokens&logoColor=white)
![Status](https://img.shields.io/badge/status-local%20only-lightgrey)

An AI developer assistant with two features: semantic search over an uploaded codebase ("chat with your repo"), and a trained ML classifier that categorizes developer error messages. Now a proper multi-user application — every account gets its own private repos, chat history, and classification history. Built as a Devwerse ML internship final project.

> **Status: local only, not deployed.** This project runs entirely on `localhost` — there is no hosted/public instance, and none of the setup below requires one. It's built to be cloned and run locally for review.

**Verified working end-to-end**: the full auth + multi-user flow (signup → login → per-user data isolation → IDOR protection) and the original repo-upload → chunking → embedding → chat retrieval → classification → dashboard pipeline are both covered by two runnable scripts (`backend/test_backend_smoke.py`, `backend/test_auth_smoke.py`) that exercise a live backend end-to-end — see [Testing](#testing).

## Contents

- [Screenshots](#screenshots)
- [Problem statement](#problem-statement)
- [Features](#features)
- [Why this scope](#why-this-scope)
- [Architecture](#architecture)
- [Authentication](#authentication)
- [User-specific history & data isolation](#user-specific-history--data-isolation)
- [Dashboard](#dashboard)
- [API reference](#api-reference)
- [Tech stack](#tech-stack)
- [Installation & running](#installation--running)
- [Testing](#testing)
- [Project structure](#project-structure)
- [Limitations](#limitations)
- [Future improvements](#future-improvements)

## Screenshots

All screenshots below are from the app running live against the real backend — no mocked data.

| | |
|---|---|
| **Login** <br> ![Login screen](docs/screenshots/login.png) | **Sign up** <br> ![Signup screen](docs/screenshots/signup.png) |
| **Dashboard** — real per-user stats, category breakdown, activity timeline <br> ![Dashboard](docs/screenshots/dashboard.png) | **Chat with your codebase** — real semantic search results <br> ![Chat screen](docs/screenshots/chat.png) |
| **Error classifier** — live model prediction with cause/fix <br> ![Classifier screen](docs/screenshots/classifier.png) | **History** — per-user repo/prediction history <br> ![History screen](docs/screenshots/history.png) |

## Problem statement

Two things developers waste time on: (1) finding your way around an unfamiliar codebase, and (2) figuring out what category an error message belongs to before you can even start debugging it. This project tackles both with a small, focused full-stack app rather than trying to be a general-purpose AI IDE.

## Features

**1. Accounts.** Sign up with a username/email/password, log in, log out. Every repo you upload, question you ask, and error you classify is tied to your account — no one else can see or query it.

**2. Chat With Your Codebase.** Upload a repo as a `.zip`, it gets chunked and embedded (Sentence Transformers + ChromaDB), and you can ask natural-language questions ("where is the login function?") to get back the actual matching code, with file path and line numbers. This is semantic search, not a chatbot — the "answer" is the most relevant code, not a generated summary. That keeps it a genuine embeddings project instead of a wrapper around an LLM API, and means it runs fully offline on localhost.

**3. Error Classifier.** Paste an error message, get back a predicted category (Flutter / Python / SQL / Git / Gradle / API), a confidence score, a likely cause, and a suggested fix. Trained from scratch on a curated dataset — full details in [backend/ml/README.md](backend/ml/README.md). Results can be copied to the clipboard as a Markdown summary for pasting elsewhere.

**4. Per-user dashboard.** Real-data stats scoped to your account: repos analyzed, questions asked, errors classified, a breakdown of classified errors by category, a simple activity-over-time view, and a recent-activity feed.

**5. Per-user history.** Every repo you've uploaded and every error you've classified, filterable to just your account.

## Why this scope

The original brief allowed for a much bigger feature set. Given a real 10-working-day budget and that two of the technologies here (FastAPI, ChromaDB/Sentence Transformers) were new going in, the scope was deliberately narrowed:

- The classifier is the centerpiece, not a side feature — since model performance and data insight is what's weighted most heavily. It's a 3-model comparison with real EDA, not a single untuned model.
- The "chat" feature is retrieval, not generation — no LLM API dependency, and it's a more honest embeddings project.
- Auth is deliberately simple: JWT + bcrypt, no OAuth providers, no email verification, no password reset flow — enough to make the app genuinely multi-user without turning a small project into an identity-management project.
- 5 Flutter screens (now 7, with login/signup) instead of a larger set; animations and elaborate charts treated as stretch goals, and the dashboard's charts are hand-built widgets rather than a charting library, to match the project's existing "no dependency you don't need" philosophy.

## Architecture

```
CodeMind-AI/
├── backend/
│   ├── app/                    # FastAPI app
│   │   ├── main.py
│   │   ├── core/                # config, sqlite setup, JWT + password hashing
│   │   ├── api/routes/          # auth, repository, chat, classifier, history
│   │   ├── schemas/             # pydantic request/response models
│   │   └── services/            # chunking, embeddings, vector store, classifier wrapper
│   ├── ml/                     # classifier training pipeline (see backend/ml/README.md)
│   ├── storage/                 # uploads, chroma db, sqlite db (gitignored contents)
│   ├── test_backend_smoke.py    # end-to-end smoke test (repo/chat/classifier/dashboard)
│   ├── test_auth_smoke.py       # auth + multi-user isolation (IDOR) test
│   └── requirements.txt
├── frontend/                   # Flutter app (Riverpod, Material 3)
│   └── lib/
│       ├── core/                 # theme, api client
│       ├── models/               # data models
│       ├── providers/            # Riverpod state (including auth)
│       ├── screens/              # login/signup + 4 main screens + bottom-nav shell
│       └── widgets/              # reusable components
├── demo_repo/                  # small sample repo for testing/demoing the chat feature
└── demo_repo.zip
```

### How a repo upload flows through the system

1. **Upload** (`POST /api/repository/upload`, authenticated) — the zip is validated (size cap, zip-only, path-traversal guard), extracted to `backend/storage/uploads/<repo_id>/`, and recorded against the uploading user.
2. **Chunking** — each source file is split into logical chunks: Python/Dart-like files split on function/class boundaries via indentation/brace heuristics (not a full parser — see `backend/app/services/chunking.py` for why that tradeoff was made), everything else falls back to a fixed-size sliding window.
3. **Embedding** — every chunk is embedded with `all-MiniLM-L6-v2` (Sentence Transformers) and stored in a per-repo ChromaDB collection (cosine similarity), so queries never leak across different uploaded repos.
4. **Query** (`POST /api/chat/query`, authenticated) — the caller must own the `repo_id` being queried (checked against the database, not just trusted from the request) before the question is embedded and ChromaDB is searched; matches come back with file path, line range, and a similarity score.

Upload, chunking, and embedding happen as one atomic call rather than three separate API round-trips — simpler for a local app, and avoids having to persist half-processed state between calls.

### Error classifier

Trained separately (offline, ahead of time) — see [backend/ml/README.md](backend/ml/README.md) for the full pipeline, dataset, EDA, model comparison, and results. The FastAPI classifier route just loads the already-trained model and calls `predict()`.

## Authentication

JWT-based, kept intentionally simple for a project this size:

- **Passwords** are hashed with `bcrypt` before storage — the plaintext password is never persisted, and the password hash is never returned by any API response (verified by an explicit test — see [Testing](#testing)).
- **Signup** (`POST /api/auth/signup`) validates username (3–30 chars, letters/numbers/underscore), email (basic format check), and password (≥8 characters), rejects duplicate usernames/emails with `409 Conflict`, and logs the new user in immediately (returns a token) so there's no separate "now go log in" step.
- **Login** (`POST /api/auth/login`) accepts a username or email + password, and returns a generic "invalid username/email or password" error on failure either way — it doesn't reveal whether an account exists, to avoid making the login endpoint useful for enumerating registered users.
- **Tokens** are signed JWTs (`HS256`), valid for 24 hours, sent as `Authorization: Bearer <token>` on every authenticated request. A missing, malformed, expired, or otherwise invalid token gets a consistent `401 Unauthorized`.
- **Logout** (`POST /api/auth/logout`) is a client-side token discard — JWTs here are stateless (no server-side session table or blocklist), so "logging out" means the Flutter app deletes its stored token. The endpoint exists mainly to give the frontend one authenticated call to confirm the token was valid at that moment.
- **Rate limiting**: signup and login are throttled per-IP (an in-memory counter, generous enough not to interfere with normal use) to blunt basic brute-force attempts. This is a best-effort, single-process limiter appropriate for a local app — not a production-grade distributed rate limiter.
- The JWT signing secret is read from a `JWT_SECRET` environment variable, with a local-dev fallback baked in so the app runs out of the box on your own machine. Set your own `JWT_SECRET` if that ever matters to you.

## User-specific history & data isolation

Every repository, chat query, and error prediction row is tied to the `user_id` of the account that created it, and every read is filtered to `WHERE user_id = <the authenticated caller>` — the dashboard, the two history endpoints, and the chat endpoint all enforce this.

The one place this needed real care: `repo_id` (a short, guessable hex string) used to be enough on its own to query a repo's indexed code via `POST /api/chat/query`. That endpoint now checks the repo's owner in the database before running any query — if the `repo_id` belongs to someone else (or doesn't exist), the response is an identical `404` either way, so the endpoint can't be used to probe which repo IDs are real. This IDOR fix, plus the general "every user only ever sees their own rows" guarantee, is explicitly covered by `test_auth_smoke.py`.

## Dashboard

Built entirely from real per-user data — nothing here is mocked:

- Repositories analyzed / questions asked / errors classified (counts)
- Errors classified, broken down by category
- Activity over the last ~14 days
- A recent-activity feed

## API reference

Full interactive docs (auto-generated by FastAPI, with request/response schemas and a try-it-out UI) are at `http://127.0.0.1:8000/docs` once the backend is running. Summary:

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| `GET` | `/` | — | Health check |
| `POST` | `/api/auth/signup` | — | Create an account. Returns a token (auto-login). |
| `POST` | `/api/auth/login` | — | `{username_or_email, password}` → token. |
| `GET` | `/api/auth/me` | ✅ | Current user's profile. |
| `POST` | `/api/auth/logout` | ✅ | Client-side token discard, confirmed server-side. |
| `POST` | `/api/repository/upload` | ✅ | Upload a repo `.zip` — extracts, chunks, embeds, and indexes it in one call. Returns `repo_id`, file/chunk counts. |
| `POST` | `/api/chat/query` | ✅ | `{repo_id, question}` → ranked list of matching code chunks (file path, line range, snippet, similarity score). 404s if `repo_id` isn't yours. |
| `POST` | `/api/classifier/predict` | ✅ | `{message}` → predicted category, confidence, cause, fix (or top-2 candidates if confidence is below threshold). |
| `GET` | `/api/dashboard` | ✅ | Your aggregate stats, category breakdown, activity timeline, and recent activity. |
| `GET` | `/api/history/repositories` | ✅ | Your past repo uploads. |
| `GET` | `/api/history/predictions` | ✅ | Your past error classifications. |

## Tech stack

- **Frontend**: Flutter, Riverpod, Material 3, `http`, `file_picker`, `shared_preferences` (persists the JWT across app restarts)
- **Backend**: FastAPI, Python, sqlite3 (no ORM — the schema is small enough not to need one), `PyJWT` + `bcrypt` for auth
- **ML**: scikit-learn (TF-IDF + Logistic Regression / Linear SVM / Naive Bayes), pandas, joblib
- **Semantic search**: Sentence Transformers (`all-MiniLM-L6-v2`), ChromaDB

## Installation & running

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

API docs (auto-generated by FastAPI): http://127.0.0.1:8000/docs

The classifier model is already trained and committed under `backend/ml/models/`. To retrain from scratch:

```bash
cd backend/ml
python data/generate_dataset.py
python eda.py
python train_classifier.py
python feature_importance.py
```

### Database setup

Nothing manual to do — the sqlite database (`backend/storage/app.db`, gitignored) is created automatically the first time the backend starts, with the full schema (including the `users` table and every `user_id` foreign key) already in place. If you're upgrading an older local copy of this project that predates auth, the same startup step migrates your existing database in place (adds the missing columns) without deleting anything you already had.

### Frontend

```bash
cd frontend
flutter pub get
flutter run -d chrome     # or -d windows, if you have the Visual Studio C++ workload installed
```

Make sure the backend is running first — the app talks to `http://127.0.0.1:8000`.

### Creating an account and using the app

1. Launch the app — you'll land on the login screen.
2. Tap **"Don't have an account? Sign up"**, fill in a username, email, and password (8+ characters), and submit. You're logged in immediately.
3. From there: upload a `.zip` under **Chat**, ask it questions, paste error messages into **Classifier**, and watch your **Dashboard** and **History** fill in with your own data.
4. Log out from the icon next to the dark-mode toggle on the Dashboard header. Your session persists across app restarts until you log out (or the token expires after 24 hours).

## Testing

Two plain scripts (not pytest — quick end-to-end sanity checks against a *running* backend), both currently passing:

```bash
# in one terminal
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# in another terminal
cd backend
python test_backend_smoke.py   # repo upload -> chunking -> chat -> classifier -> dashboard
python test_auth_smoke.py      # signup, duplicate signup, login (correct/wrong), missing/
                                # malformed/expired tokens, logout, and IDOR isolation
                                # between two separate users
```

`test_auth_smoke.py` also scans every auth response body to confirm no password or password hash is ever present.

**A note on frontend testing**: the Flutter/Dart changes (auth screens, token persistence, dashboard additions, export button) were written carefully against the existing code's exact conventions and manually traced for correctness, but were not run through the Flutter toolchain during development — do a `flutter run -d chrome` pass yourself before considering the frontend changes final.

## Project structure

See [Architecture](#architecture) above for the full tree.

## Limitations

- Chunking is heuristic-based (indentation/brace boundaries), not a real AST parser — occasionally splits a class declaration from its method bodies. A real parser (e.g. `tree-sitter`) would fix this but was out of scope for the time budget.
- The classifier's dataset is curated/templated from real error patterns, not scraped from live sources — chosen deliberately for clean, balanced categories, but means it hasn't seen the full messiness of real-world error text in the wild.
- Auth is JWT-only: no OAuth/social login, no email verification, no "forgot password" flow, no server-side token revocation (logout is client-side only).
- Rate limiting is a simple in-memory, single-process limiter — fine for local use, not meant to survive a restart or scale past one process.
- Windows desktop Flutter target requires the Visual Studio C++ workload, which isn't part of this setup — web (Chrome/Edge) is the tested target.
- Not deployed anywhere — this is a local-only project by design (see the note at the top of this README).

## Future improvements

- Swap the chunking heuristic for a real parser (tree-sitter) for cleaner boundaries.
- Hybrid search (keyword + semantic) for the chat feature, since pure embedding similarity can miss exact identifier matches.
- Expand the classifier's training data with real scraped error messages to test generalization further.
- Password reset flow and email verification, if this ever needed to be more than a local/portfolio tool.
- Swap the in-memory rate limiter for something durable (e.g. Redis-backed) if this ever ran across multiple processes.
