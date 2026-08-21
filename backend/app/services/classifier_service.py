"""Thin wrapper around ml/predict.py so the API layer doesn't reach into ml/ directly."""

import sys
from pathlib import Path

ML_DIR = Path(__file__).resolve().parents[2] / "ml"
sys.path.insert(0, str(ML_DIR))

from predict import predict as predict_error  # noqa: E402


def classify_error(message: str) -> dict:
    return predict_error(message)
