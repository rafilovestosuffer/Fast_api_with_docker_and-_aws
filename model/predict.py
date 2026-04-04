"""
Model loading and inference logic.
Loads the trained pipeline artifact and exposes predict_output().
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
from loguru import logger

MODEL_PATH = os.path.join(os.path.dirname(__file__), "insurance_model.pkl")
META_PATH  = os.path.join(os.path.dirname(__file__), "model_meta.json")

# ── Load model at import time ─────────────────────────────────────────────────
model         = None
MODEL_VERSION = "unknown"

try:
    model = joblib.load(MODEL_PATH)
    logger.info(f"Model loaded from {MODEL_PATH}")
except FileNotFoundError:
    logger.warning(
        "Model artifact not found. Run `python -m model.train` to generate it."
    )

try:
    with open(META_PATH) as f:
        _meta         = json.load(f)
        MODEL_VERSION = _meta.get("version", "unknown")
        logger.info(f"Model version: {MODEL_VERSION}")
except FileNotFoundError:
    logger.warning("model_meta.json not found.")


# ── Inference ─────────────────────────────────────────────────────────────────
def predict_output(user_input: dict) -> dict:
    """
    Run inference on a single user_input dict.

    Expected keys:
        bmi, age_group, lifestyle_risk, city_tier, income_lpa, occupation

    Returns:
        {
            "predicted_category": str,
            "confidence": float,
            "class_probabilities": dict[str, float],
        }
    """
    if model is None:
        raise RuntimeError(
            "Model is not loaded. Run `python -m model.train` first."
        )

    df = pd.DataFrame([{
        "bmi":            user_input["bmi"],
        "age_group":      user_input["age_group"],
        "lifestyle_risk": user_input["lifestyle_risk"],
        "city_tier":      user_input["city_tier"],
        "income_lpa":     user_input["income_lpa"],
        "occupation":     user_input["occupation"],
    }])

    probabilities  = model.predict_proba(df)[0]
    classes        = model.classes_
    predicted_idx  = int(np.argmax(probabilities))
    predicted_class = classes[predicted_idx]
    confidence      = float(probabilities[predicted_idx])

    class_probs = {
        cls: round(float(prob), 4)
        for cls, prob in zip(classes, probabilities)
    }

    return {
        "predicted_category":  predicted_class,
        "confidence":          round(confidence, 4),
        "class_probabilities": class_probs,
    }
