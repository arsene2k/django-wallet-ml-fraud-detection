
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    average_precision_score,
    roc_auc_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)


# File locations
BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = BASE_DIR / "data" / "transactions.csv"

ARTIFACTS_DIR = BASE_DIR / "artifacts"


def train_model():

    print("Loading transaction dataset...")

    dataset = pd.read_csv(DATA_PATH)

    # Input features
    features = [
        "amount_gbp",
        "sender_balance_gbp",
        "amount_to_balance_ratio",
        "transactions_last_hour",
        "account_age_days",
        "new_recipient",
        "average_previous_amount_gbp"
    ]

    X = dataset[features]
    y = dataset["is_fraud"]

    # Split into training and temporary data
    X_train, X_temp, y_train, y_temp = train_test_split(
        X,
        y,
        test_size=0.4,
        random_state=42,
        stratify=y
    )

    # Split temporary data into validation and test data
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp,
        y_temp,
        test_size=0.5,
        random_state=42,
        stratify=y_temp
    )

    print(f"Training samples: {len(X_train)}")
    print(f"Validation samples: {len(X_val)}")
    print(f"Testing samples: {len(X_test)}")

    # Create Random Forest classifier
    model = RandomForestClassifier(
        n_estimators=150,
        max_depth=12,
        min_samples_leaf=5,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )

    # Train the model
    print("\nTraining Random Forest model...")

    model.fit(X_train, y_train)

    print("Model training completed!")

    # Identify the fraud probability column
    fraud_index = list(model.classes_).index(1)

    # Calculate validation probabilities
    validation_probabilities = model.predict_proba(
        X_val
    )[:, fraud_index]

    # Select the best threshold using validation data
    best_threshold = 0.5
    best_f1 = -1

    for threshold in np.arange(0.05, 0.96, 0.01):

        validation_predictions = (
            validation_probabilities >= threshold
        ).astype(int)

        score = f1_score(
            y_val,
            validation_predictions,
            zero_division=0
        )

        if score > best_f1:
            best_f1 = score
            best_threshold = float(threshold)

    # Round threshold before final evaluation
    best_threshold = round(best_threshold, 2)

    print(
        f"\nBest fraud threshold: "
        f"{best_threshold:.2f}"
    )

    # Evaluate using unseen test data
    test_probabilities = model.predict_proba(
        X_test
    )[:, fraud_index]

    predictions = (
        test_probabilities >= best_threshold
    ).astype(int)

    # Calculate confusion matrix
    cm = confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1]
    )

    tn, fp, fn, tp = cm.ravel()

    # Save evaluation results
    metrics = {
        "total_transactions": len(dataset),
        "training_samples": len(X_train),
        "validation_samples": len(X_val),
        "testing_samples": len(X_test),

        "fraud_threshold": best_threshold,

        "accuracy": float(
            accuracy_score(y_test, predictions)
        ),

        "precision": float(
            precision_score(
                y_test,
                predictions,
                zero_division=0
            )
        ),

        "recall": float(
            recall_score(
                y_test,
                predictions,
                zero_division=0
            )
        ),

        "f1_score": float(
            f1_score(
                y_test,
                predictions,
                zero_division=0
            )
        ),

        "roc_auc": float(
            roc_auc_score(
                y_test,
                test_probabilities
            )
        ),

        "average_precision": float(
            average_precision_score(
                y_test,
                test_probabilities
            )
        ),

        "false_positive_rate": float(
            fp / (fp + tn)
        ),

        "baseline_accuracy": float(
            (y_test == 0).mean()
        ),

        "confusion_matrix": {
            "true_negatives": int(tn),
            "false_positives": int(fp),
            "false_negatives": int(fn),
            "true_positives": int(tp)
        },

        "feature_importance": {
            feature: float(importance)
            for feature, importance in zip(
                features,
                model.feature_importances_
            )
        }
    }

    # Create output folder
    ARTIFACTS_DIR.mkdir(exist_ok=True)

    # Save trained model
    model_path = ARTIFACTS_DIR / "fraud_model.joblib"

    joblib.dump(model, model_path)

    # Save evaluation metrics
    metrics_path = ARTIFACTS_DIR / "metrics.json"

    with open(metrics_path, "w") as file:
        json.dump(metrics, file, indent=4)

    # Generate confusion matrix image
    ConfusionMatrixDisplay(
        confusion_matrix=cm,
        display_labels=["Legitimate", "Fraud"]
    ).plot(cmap="Blues")

    plt.title("Fraud Detection — Confusion Matrix")

    plt.tight_layout()

    plt.savefig(
        ARTIFACTS_DIR / "confusion_matrix.png",
        dpi=200
    )

    plt.close()

    # Generate feature importance chart
    importance = pd.Series(
        model.feature_importances_,
        index=features
    ).sort_values()

    importance.plot(
        kind="barh",
        color="seagreen",
        figsize=(9, 5)
    )

    plt.title("Fraud Detection — Feature Importance")
    plt.xlabel("Importance")
    plt.tight_layout()

    plt.savefig(
        ARTIFACTS_DIR / "feature_importance.png",
        dpi=200
    )

    plt.close()

    # Display final results
    print("\n========== MODEL RESULTS ==========")

    for metric in [
        "accuracy",
        "precision",
        "recall",
        "f1_score",
        "roc_auc",
        "average_precision",
        "false_positive_rate",
        "baseline_accuracy"
    ]:

        print(f"{metric}: {metrics[metric]:.2%}")

    print("\nClassification Report:")

    print(
        classification_report(
            y_test,
            predictions,
            target_names=["Legitimate", "Fraud"],
            zero_division=0
        )
    )

    print("\nConfusion Matrix:")
    print(cm)

    print("\nModel saved successfully!")
    print(f"Model location: {model_path}")
    print(f"Metrics location: {metrics_path}")


if __name__ == "__main__":
    train_model()
