
import json
import joblib
import pandas as pd
import numpy as np

from pathlib import Path
from functools import lru_cache


# File locations
BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "artifacts" / "fraud_model.joblib"

METRICS_PATH = BASE_DIR / "artifacts" / "metrics.json"


# Load the trained model and fraud threshold
@lru_cache(maxsize=1)
def load_model():

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Fraud detection model not found. Train the model first."
        )

    model = joblib.load(MODEL_PATH)

    with open(METRICS_PATH, "r") as file:
        metrics = json.load(file)

    threshold = float(metrics["fraud_threshold"])

    return model, threshold


# Analyse a transaction
def predict_fraud(features):

    model, threshold = load_model()

    # Get required features
    expected_features = list(model.feature_names_in_)

    # Check for missing information
    missing_features = [
        feature
        for feature in expected_features
        if feature not in features
    ]

    if missing_features:
        raise ValueError(
            f"Missing features: {missing_features}"
        )

    # Convert values into numerical format
    values = [
        float(features[feature])
        for feature in expected_features
    ]

    if not np.isfinite(values).all():
        raise ValueError(
            "Transaction contains invalid values"
        )

    # Prepare transaction for machine learning
    transaction_data = pd.DataFrame(
        [values],
        columns=expected_features
    )

    fraud_index = list(model.classes_).index(1)

    # Calculate fraud model score
    probability = float(
        model.predict_proba(
            transaction_data
        )[0][fraud_index]
    )

    risk_score = round(probability * 100, 2)

    is_suspicious = probability >= threshold

    # Assign risk level
    if is_suspicious:
        risk_level = "HIGH"

    elif probability >= 0.40:
        risk_level = "MEDIUM"

    else:
        risk_level = "LOW"

    # Return transaction assessment
    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "is_suspicious": is_suspicious,
        "alert_threshold": round(threshold * 100, 2)
    }


# Test the prediction system
if __name__ == "__main__":

    normal_transaction = {
        "amount_gbp": 25,
        "sender_balance_gbp": 750,
        "amount_to_balance_ratio": 25 / 750,
        "transactions_last_hour": 1,
        "account_age_days": 365,
        "new_recipient": 0,
        "average_previous_amount_gbp": 50
    }

    suspicious_transaction = {
        "amount_gbp": 700,
        "sender_balance_gbp": 750,
        "amount_to_balance_ratio": 700 / 750,
        "transactions_last_hour": 8,
        "account_age_days": 5,
        "new_recipient": 1,
        "average_previous_amount_gbp": 30
    }

    print("\nNORMAL TRANSACTION:")

    print(
        json.dumps(
            predict_fraud(normal_transaction),
            indent=4
        )
    )

    print("\nSUSPICIOUS TRANSACTION:")

    print(
        json.dumps(
            predict_fraud(suspicious_transaction),
            indent=4
        )
    )
