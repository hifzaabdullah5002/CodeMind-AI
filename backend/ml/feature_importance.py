"""
Top TF-IDF terms driving each category, using the trained Logistic
Regression model's coefficients (one-vs-rest, so each class has its own
coefficient vector -- the highest ones are the terms that push a message
toward that class).

    python backend/ml/feature_importance.py
"""

from pathlib import Path

import joblib
import numpy as np

ML_DIR = Path(__file__).resolve().parent
MODELS_DIR = ML_DIR / "models"
RESULTS_DIR = ML_DIR / "results"


def top_terms_per_class(top_n: int = 10):
    pipeline = joblib.load(MODELS_DIR / "logistic_regression.joblib")
    vectorizer = pipeline.named_steps["tfidf"]
    classifier = pipeline.named_steps["classifier"]

    terms = np.array(vectorizer.get_feature_names_out())
    lines = []
    for class_idx, class_name in enumerate(classifier.classes_):
        coefs = classifier.coef_[class_idx]
        top_idx = np.argsort(coefs)[::-1][:top_n]
        lines.append(f"\n{class_name}:")
        lines.append(", ".join(f"{terms[i]} ({coefs[i]:.2f})" for i in top_idx))
    return "\n".join(lines)


if __name__ == "__main__":
    report = "Top TF-IDF terms per category (Logistic Regression coefficients):\n" + top_terms_per_class()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "feature_importance_report.txt").write_text(report, encoding="utf-8")
    print(report)
