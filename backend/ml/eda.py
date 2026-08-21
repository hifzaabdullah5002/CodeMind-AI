"""
EDA for the error-message dataset: class balance, message length, and the
most frequent terms per category. Writes results/eda_report.txt and a
couple of figures.

    python backend/ml/eda.py
"""

from collections import Counter
from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ML_DIR = Path(__file__).resolve().parent
DATA_PATH = ML_DIR / "data" / "error_dataset.csv"
RESULTS_DIR = ML_DIR / "results"
FIGURES_DIR = RESULTS_DIR / "figures"

STOPWORDS = {
    "the", "a", "an", "is", "was", "to", "in", "for", "of", "on", "at", "and",
    "or", "with", "by", "this", "that", "not", "be", "has", "have", "it",
    "as", "from", "task", "app",
}


def tokenize(text: str):
    return [t for t in re.findall(r"[a-zA-Z']+", text.lower()) if t not in STOPWORDS and len(t) > 2]


def run_eda(df: pd.DataFrame) -> str:
    lines = []

    def section(title):
        lines.append("\n" + "=" * 70)
        lines.append(title)
        lines.append("=" * 70)

    section("DATASET SHAPE")
    lines.append(f"Rows: {df.shape[0]}, Columns: {df.shape[1]}")

    section("CLASS BALANCE")
    lines.append(df["category"].value_counts().to_string())

    section("MESSAGE LENGTH (characters) BY CATEGORY")
    df["length"] = df["message"].str.len()
    lines.append(df.groupby("category")["length"].describe()[["mean", "min", "max"]].to_string())

    section("TOP 10 TERMS PER CATEGORY (stopwords removed)")
    for category in sorted(df["category"].unique()):
        texts = df.loc[df["category"] == category, "message"]
        tokens = [tok for msg in texts for tok in tokenize(msg)]
        top = Counter(tokens).most_common(10)
        lines.append(f"\n{category}:")
        lines.append(", ".join(f"{term} ({count})" for term, count in top))

    section("DUPLICATE MESSAGES")
    lines.append(f"Exact duplicates: {df['message'].duplicated().sum()}")

    return "\n".join(lines)


def make_figures(df: pd.DataFrame) -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(7, 4))
    df["category"].value_counts().plot(kind="bar", ax=ax, color="#4C72B0")
    ax.set_title("Class Balance")
    ax.set_ylabel("Count")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "class_balance.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    df.boxplot(column="length", by="category", ax=ax, rot=30)
    ax.set_title("Message Length by Category")
    ax.set_ylabel("Characters")
    plt.suptitle("")
    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "message_length_by_category.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    data = pd.read_csv(DATA_PATH)
    report = run_eda(data)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "eda_report.txt").write_text(report, encoding="utf-8")
    make_figures(data)
    print(report)
    print(f"\nSaved to {RESULTS_DIR}")
