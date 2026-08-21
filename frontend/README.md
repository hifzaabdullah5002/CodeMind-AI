# CodeMind AI — Frontend

Flutter app (Riverpod, Material 3) for CodeMind AI. Talks to the FastAPI backend at `http://127.0.0.1:8000` — start that first (see the root [README](../README.md)).

## Screens

- **Splash** — brief branded loading screen, transitions to the main shell
- **Dashboard** — live stats (repos analyzed, questions asked, errors classified) and a recent-activity feed, both pulled from the backend
- **Chat** — upload a repo `.zip`, then ask natural-language questions about it; results are the actual matching code (semantic search, not a chatbot)
- **Classifier** — paste an error message, get a category, confidence, cause, and fix
- **History** — past repo uploads and past error classifications, tabbed

## Running

```bash
flutter pub get
flutter run -d chrome      # or -d windows, if you have the Visual Studio C++ workload installed
```

## Structure

```
lib/
├── core/
│   ├── api/api_client.dart     # all backend HTTP calls in one place
│   ├── theme/app_theme.dart    # Material 3 theme, light + dark
│   └── file_icons.dart         # file-extension -> icon/color mapping
├── models/models.dart          # response models (RepoInfo, ChatMatch, PredictionResult, DashboardStats)
├── providers/providers.dart    # Riverpod providers (API client, dashboard/history data, chat state)
├── screens/                    # one file per screen + home_shell.dart (bottom-nav host)
└── widgets/                    # reusable pieces (StatCard, MatchCard, FadeSlideIn)
```

## Notes

- State is in-memory (Riverpod), not persisted — the currently-uploaded repo resets on app restart. History persists on the backend (SQLite), so past uploads/predictions still show up in the History tab across restarts.
- `flutter analyze` is clean (0 issues) as of the last verified run.
