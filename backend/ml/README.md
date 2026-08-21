# Error Classifier — ML Pipeline

Standalone text classifier: given a raw error message, predict which of 6 categories it belongs to (Flutter, Python, SQL, Git, Gradle, API), with a confidence score, likely cause, and suggested fix. This is the piece the internship grading criteria weight most, so it's built and evaluated on its own before being wired into the FastAPI backend.

## Dataset

`data/generate_dataset.py` builds `data/error_dataset.csv`: 540 rows, 90 per category, perfectly balanced. Not scraped, not hand-typed one at a time either — it's built from real, recognizable error patterns for each ecosystem (actual Gradle task-failure formats, actual Python traceback formats, actual git error strings, etc.) filled in with varied realistic values (file names, table names, versions) so there's genuine lexical variety without inventing fake error formats. Every generated message is a realistic instance of something you'd actually see from that tool.

Regenerate it: `python data/generate_dataset.py` (seeded, `random.seed(42)`, so it's reproducible).

## EDA

`python eda.py` → `results/eda_report.txt` + 2 figures. Key findings:
- Perfectly balanced: 90 rows/category, no class imbalance to handle
- Message length varies by category (Gradle messages run longest — task paths and stack trace fragments; SQL/Git run shortest)
- Top terms per category are cleanly separated (e.g. `gradle`/`could`/`android` for Gradle Error, `table`/`column`/`operationalerror` for SQL Error) — caught and fixed a real bug here where `.dart` filenames were leaking into Python-category examples via a shared filler pool, which would have diluted the category signal

## Models

`python train_classifier.py` trains 3 models behind an identical `TfidfVectorizer(ngram_range=(1,2)) → classifier` pipeline, on the same 80/20 stratified split (`random_state=42`):

| Model | Macro F1 |
|---|---|
| **Naive Bayes** | **0.9545** (best, saved as `best_model.joblib`) |
| Logistic Regression | 0.9536 |
| Linear SVM | 0.9536 |

All three land within 0.001 of each other. That's not a fluke — it means the categories are lexically distinct enough (different tools produce very different error vocabularies) that the specific classifier matters less than having good features. Full per-class precision/recall/F1 and confusion matrices are in `results/training_report.txt`.

**Generalization check** (not just train/test split): 6 hand-written messages phrased nothing like the templates (different structure, casual phrasing) were tested against the saved model — 6/6 correct. Confirms it learned real category vocabulary, not just memorized template fragments.

## Feature importance

`python feature_importance.py` → `results/feature_importance_report.txt`. Pulls top TF-IDF terms per category from the Logistic Regression coefficients — e.g. `fatal`/`branch`/`merge`/`conflict` drive Git Error, `table`/`column`/`operationalerror` drive SQL Error. Confirms the model is keying on genuinely category-specific vocabulary, not noise.

## Inference

`predict.py` loads `best_model.joblib` and returns category + confidence + cause + fix. Below a confidence threshold (0.45), it doesn't force a guess — it returns the top-2 candidates and says so instead. Cause/fix text is a small lookup table per category (6 entries), not model-generated — no need for that to be ML when a short human-written explanation per category is more reliable and just as fast.

```bash
python predict.py "Execution failed for task ':app:compileDebugKotlin'."
```

## Files

```
ml/
├── data/
│   ├── generate_dataset.py   # builds error_dataset.csv
│   └── error_dataset.csv
├── eda.py
├── train_classifier.py
├── feature_importance.py
├── predict.py
├── models/                   # saved .joblib pipelines (all 3 + best_model.joblib)
├── results/                  # reports + figures from the above scripts
└── requirements.txt          # minimal deps for retraining standalone (pandas/sklearn/etc.)
```
