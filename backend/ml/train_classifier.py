"""
Trains and compares 3 text classifiers (Logistic Regression, Linear SVM,
Multinomial Naive Bayes) on the error-message dataset, each behind an
identical TfidfVectorizer -> classifier pipeline fit only on the training
split. Saves the best model + a comparison report to results/.

    python backend/ml/train_classifier.py
"""

from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

ML_DIR = Path(__file__).resolve().parent
DATA_PATH = ML_DIR / "data" / "error_dataset.csv"
MODELS_DIR = ML_DIR / "models"
RESULTS_DIR = ML_DIR / "results"

RANDOM_STATE = 42


def get_models():
    return {
        "logistic_regression": LogisticRegression(max_iter=1000, random_state=RANDOM_STATE),
        "linear_svm": LinearSVC(random_state=RANDOM_STATE),
        "naive_bayes": MultinomialNB(),
    }


def build_pipeline(classifier):
    return Pipeline(steps=[
        ("tfidf", TfidfVectorizer(lowercase=True, stop_words="english", ngram_range=(1, 2), min_df=2)),
        ("classifier", classifier),
    ])


def train_and_evaluate():
    df = pd.read_csv(DATA_PATH)
    X_train, X_test, y_train, y_test = train_test_split(
        df["message"], df["category"], test_size=0.2, stratify=df["category"], random_state=RANDOM_STATE
    )
    print(f"Train: {len(X_train)} rows, Test: {len(X_test)} rows")

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    report_lines = []
    scores = {}
    fitted = {}

    for name, clf in get_models().items():
        pipeline = build_pipeline(clf)
        pipeline.fit(X_train, y_train)
        y_pred = pipeline.predict(X_test)

        macro_f1 = f1_score(y_test, y_pred, average="macro")
        scores[name] = macro_f1
        fitted[name] = pipeline

        report_lines.append(f"\n{'=' * 70}\nModel: {name}\n{'=' * 70}")
        report_lines.append(classification_report(y_test, y_pred, digits=3))
        report_lines.append("Confusion matrix (rows=actual, cols=predicted):")
        report_lines.append(str(confusion_matrix(y_test, y_pred, labels=sorted(df["category"].unique()))))
        report_lines.append(f"Labels order: {sorted(df['category'].unique())}")

        joblib.dump(pipeline, MODELS_DIR / f"{name}.joblib")

    best_name = max(scores, key=scores.get)
    report_lines.append(f"\n{'=' * 70}\nMACRO F1 COMPARISON\n{'=' * 70}")
    for name, f1 in sorted(scores.items(), key=lambda x: -x[1]):
        marker = "  <-- best" if name == best_name else ""
        report_lines.append(f"{name}: {f1:.4f}{marker}")

    joblib.dump(fitted[best_name], MODELS_DIR / "best_model.joblib")
    report_lines.append(f"\nBest model saved as best_model.joblib: {best_name}")

    report_text = "\n".join(report_lines)
    (RESULTS_DIR / "training_report.txt").write_text(report_text, encoding="utf-8")
    print(report_text)

    return fitted, best_name, scores


if __name__ == "__main__":
    train_and_evaluate()
