"""
Training script for the Insurance Premium Prediction model.
Generates synthetic data, trains a RandomForestClassifier, and saves the artifact.

Usage:
    python -m model.train
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
import mlflow
import mlflow.sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OrdinalEncoder
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.metrics import classification_report, accuracy_score, f1_score
from core.config import get_settings

RANDOM_STATE = 42
MODEL_PATH = os.path.join(os.path.dirname(__file__), "insurance_model.pkl")
META_PATH  = os.path.join(os.path.dirname(__file__), "model_meta.json")
MODEL_VERSION = "1.0.0"

OCCUPATION_CATEGORIES = [
    "retired", "freelancer", "student",
    "government_job", "business_owner", "unemployed", "private_job"
]
AGE_GROUP_CATEGORIES   = ["young", "adult", "middle_aged", "senior"]
LIFESTYLE_CATEGORIES   = ["low", "medium", "high"]


def generate_data(n: int = 10_000) -> pd.DataFrame:
    rng = np.random.default_rng(RANDOM_STATE)

    age_groups      = rng.choice(AGE_GROUP_CATEGORIES, n, p=[0.15, 0.35, 0.30, 0.20])
    lifestyle_risks = rng.choice(LIFESTYLE_CATEGORIES,  n, p=[0.50, 0.35, 0.15])
    city_tiers      = rng.choice([1, 2, 3],              n, p=[0.25, 0.45, 0.30])
    occupations     = rng.choice(OCCUPATION_CATEGORIES,  n)
    income_lpa      = np.clip(rng.exponential(scale=8, size=n), 0.5, 80)
    bmi             = np.clip(rng.normal(loc=25, scale=5, size=n), 15, 45)

    # Deterministic label logic (mirrors real-world underwriting rules)
    score = np.zeros(n)
    score += np.where(lifestyle_risks == "high",   3.0, 0)
    score += np.where(lifestyle_risks == "medium",  1.5, 0)
    score += np.where(age_groups == "senior",       2.0, 0)
    score += np.where(age_groups == "middle_aged",  1.0, 0)
    score += np.where(age_groups == "young",        0.5, 0)
    score += np.where(city_tiers == 3,              0.5, 0)
    score += np.where(city_tiers == 1,             -0.5, 0)
    score += np.where(income_lpa < 5,               1.0, 0)
    score += np.where(income_lpa > 20,             -1.0, 0)
    score += np.where(bmi > 30,                     0.8, 0)
    score += np.where(occupations == "unemployed",  0.5, 0)
    score += rng.normal(0, 0.5, n)          # noise

    labels = np.where(score >= 4, "High", np.where(score >= 2, "Medium", "Low"))

    return pd.DataFrame({
        "bmi":            bmi,
        "age_group":      age_groups,
        "lifestyle_risk": lifestyle_risks,
        "city_tier":      city_tiers,
        "income_lpa":     income_lpa,
        "occupation":     occupations,
        "label":          labels,
    })


def build_pipeline() -> Pipeline:
    categorical_features = ["age_group", "lifestyle_risk", "occupation"]
    numerical_features   = ["bmi", "city_tier", "income_lpa"]

    preprocessor = ColumnTransformer(transformers=[
        ("cat", OrdinalEncoder(
            categories=[AGE_GROUP_CATEGORIES, LIFESTYLE_CATEGORIES, OCCUPATION_CATEGORIES],
            handle_unknown="use_encoded_value",
            unknown_value=-1,
        ), categorical_features),
        ("num", "passthrough", numerical_features),
    ])

    return Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("classifier",   RandomForestClassifier(
            n_estimators=200,
            max_depth=12,
            min_samples_split=5,
            random_state=RANDOM_STATE,
            n_jobs=-1,
            class_weight="balanced",
        )),
    ])


def train():
    settings = get_settings()

    mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
    mlflow.set_experiment(settings.MLFLOW_EXPERIMENT_NAME)

    print("Generating synthetic training data...")
    df = generate_data(n=15_000)

    X = df.drop(columns=["label"])
    y = df["label"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )

    print(f"Train: {len(X_train)} | Test: {len(X_test)}")

    with mlflow.start_run(run_name=f"rf-v{MODEL_VERSION}"):
        mlflow.log_params({
            "n_estimators":   200,
            "max_depth":      12,
            "random_state":   RANDOM_STATE,
            "training_size":  len(X_train),
            "test_size":      len(X_test),
            "model_version":  MODEL_VERSION,
        })

        pipeline = build_pipeline()
        pipeline.fit(X_train, y_train)

        y_pred = pipeline.predict(X_test)
        acc    = accuracy_score(y_test, y_pred)
        f1     = f1_score(y_test, y_pred, average="weighted")

        mlflow.log_metrics({"accuracy": round(acc, 4), "f1_weighted": round(f1, 4)})
        mlflow.sklearn.log_model(pipeline, "model")

        print(f"\nAccuracy: {acc:.4f} | F1: {f1:.4f}")
        print(classification_report(y_test, y_pred))

    joblib.dump(pipeline, MODEL_PATH)
    print(f"Model saved → {MODEL_PATH}")

    meta = {
        "version":          MODEL_VERSION,
        "accuracy":         round(acc, 4),
        "f1_weighted":      round(f1, 4),
        "features":         ["bmi", "age_group", "lifestyle_risk", "city_tier", "income_lpa", "occupation"],
        "target_classes":   ["Low", "Medium", "High"],
        "algorithm":        "RandomForestClassifier",
        "training_samples": len(X_train),
    }
    with open(META_PATH, "w") as f:
        json.dump(meta, f, indent=2)
    print(f"Metadata saved → {META_PATH}")


if __name__ == "__main__":
    train()
