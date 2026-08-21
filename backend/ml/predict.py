"""
Loads the trained classifier and turns a raw error message into a
prediction: category, confidence, likely cause, and a suggested fix.

Below CONFIDENCE_THRESHOLD, we don't force a guess -- we say so and show
the top-2 candidates instead. A model that always picks *something* looks
confident right up until it's shown something outside its training
categories, which is exactly the kind of question a demo audience asks.

    python backend/ml/predict.py "Execution failed for task ':app:compileDebugKotlin'."
"""

import sys
from pathlib import Path

import joblib

ML_DIR = Path(__file__).resolve().parent
MODEL_PATH = ML_DIR / "models" / "best_model.joblib"

CONFIDENCE_THRESHOLD = 0.45

CAUSE_AND_FIX = {
    "Flutter Error": {
        "cause": "Usually a null value reaching a widget, a layout constraint problem, or a "
                 "missing null check in the widget tree.",
        "fix": "Check the stack trace for the widget name, verify null-safety on the field "
               "involved, and confirm the widget has bounded constraints (wrap in Expanded/"
               "SizedBox if it's a layout overflow).",
    },
    "Python Error": {
        "cause": "A type mismatch, a missing/renamed attribute, an unhandled None, or a module "
                 "that isn't installed in the current environment.",
        "fix": "Read the traceback bottom-up to find the failing line, confirm the object "
               "isn't None before accessing attributes, and check `pip list` if it's an "
               "import error.",
    },
    "SQL Error": {
        "cause": "A syntax mistake in the query, a table/column that doesn't exist (or was "
                 "renamed), or a constraint (unique/foreign key/not-null) being violated.",
        "fix": "Run the query directly against the database to isolate the syntax issue, "
               "confirm the table/column names against the current schema, and check for "
               "constraint violations in the data being inserted.",
    },
    "Git Error": {
        "cause": "A diverged branch history, an unresolved merge conflict, or an auth/remote "
                 "configuration problem.",
        "fix": "Run `git status` and `git log --oneline --graph` to see where history "
               "diverged, resolve conflicts manually if flagged, or check remote URL/"
               "credentials with `git remote -v`.",
    },
    "Gradle Error": {
        "cause": "A dependency version conflict, a misconfigured build.gradle, or a Gradle/"
                 "Android Gradle Plugin version mismatch.",
        "fix": "Run the build with `--stacktrace` for the real underlying cause, check for "
               "duplicate/conflicting dependency versions, and confirm the Gradle wrapper "
               "version matches what the AGP version requires.",
    },
    "API Error": {
        "cause": "An auth/token problem, a wrong or unreachable endpoint, or the server "
                 "rejecting the request format.",
        "fix": "Confirm the endpoint URL and auth header are correct, check the response body "
               "for a more specific error message, and verify the API is actually reachable "
               "(not a network/CORS/timeout issue).",
    },
}


def predict(message: str) -> dict:
    pipeline = joblib.load(MODEL_PATH)
    classes = pipeline.named_steps["classifier"].classes_

    # LinearSVC has no predict_proba; the other two models do. Handle both.
    if hasattr(pipeline.named_steps["classifier"], "predict_proba"):
        probs = pipeline.predict_proba([message])[0]
    else:
        scores = pipeline.decision_function([message])[0]
        exp_scores = [pow(2.718281828, s) for s in scores]
        total = sum(exp_scores)
        probs = [s / total for s in exp_scores]

    ranked = sorted(((str(c), float(p)) for c, p in zip(classes, probs)), key=lambda x: -x[1])
    top_category, top_confidence = ranked[0]

    if top_confidence < CONFIDENCE_THRESHOLD:
        return {
            "confident": False,
            "message": message,
            "top_candidates": [{"category": c, "confidence": round(p, 3)} for c, p in ranked[:2]],
            "note": "Not confident enough to commit to one category -- showing the closest matches instead.",
        }

    info = CAUSE_AND_FIX[top_category]
    return {
        "confident": True,
        "message": message,
        "predicted_category": top_category,
        "confidence": round(top_confidence, 3),
        "possible_cause": info["cause"],
        "suggested_fix": info["fix"],
    }


if __name__ == "__main__":
    text = " ".join(sys.argv[1:]) or "Execution failed for task ':app:compileDebugKotlin'."
    result = predict(text)
    for key, value in result.items():
        print(f"{key}: {value}")
