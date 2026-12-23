"""Train the classifier and print its cross-validated accuracy: python train_model.py"""
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict

HERE = Path(__file__).parent
MODEL = HERE / "model.joblib"


def load():
    X = pd.DataFrame(json.loads((HERE / "data.json").read_text()))
    return X, X.pop("disease")


def train():
    X, y = load()
    model = LogisticRegression(max_iter=1000).fit(X, y)
    joblib.dump(model, MODEL)
    return model


def evaluate():
    # Many rows are identical, so keep each symptom pattern in a single fold.
    # Otherwise the test folds would contain patterns seen in training.
    X, y = load()
    patterns = X.astype(str).agg("".join, axis=1)
    folds = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=0)
    predicted = cross_val_predict(LogisticRegression(max_iter=1000), X, y, groups=patterns, cv=folds)
    return classification_report(y, predicted, digits=3)


if __name__ == "__main__":
    print(evaluate())
    train()
    print(f"saved {MODEL.name}")
