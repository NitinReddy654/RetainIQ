"""Churn prediction pipeline for RetainIQ.

Author: Nitin Reddy Bommidi
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


FEATURE_COLUMNS = [
    "recency_days",
    "frequency_days",
    "monetary_value",
    "total_sessions",
    "avg_weekly_sessions",
    "session_trend_pct",
    "products_adopted",
    "total_feature_actions",
    "total_tickets",
    "high_priority_tickets",
    "avg_satisfaction_score",
    "tenure_days",
    "current_mrr",
    "has_cancelled_subscription",
]


def _risk_category(probability: float) -> str:
    if probability >= 0.75:
        return "Critical"
    if probability >= 0.55:
        return "High"
    if probability >= 0.35:
        return "Medium"
    return "Low"


def train_and_score(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    features = df[FEATURE_COLUMNS].fillna(0)
    labels = df["is_churned"].astype(int)

    if labels.nunique() < 2:
        probabilities = np.full(len(df), 0.5)
        metrics = {"auc": None, "precision": None, "recall": None}
    else:
        X_train, X_test, y_train, y_test = train_test_split(
            features, labels, test_size=0.25, random_state=42, stratify=labels
        )
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)

        model = LogisticRegression(max_iter=1000, class_weight="balanced")
        model.fit(X_train_scaled, y_train)
        probabilities = model.predict_proba(scaler.transform(features))[:, 1]

        test_probs = model.predict_proba(X_test_scaled)[:, 1]
        test_preds = (test_probs >= 0.5).astype(int)
        metrics = {
            "auc": round(float(roc_auc_score(y_test, test_probs)), 4),
            "precision": round(float(precision_score(y_test, test_preds, zero_division=0)), 4),
            "recall": round(float(recall_score(y_test, test_preds, zero_division=0)), 4),
        }

    output = df[["customer_id", "segment", "current_mrr"]].copy()
    output["churn_probability"] = probabilities.round(4)
    output["risk_category"] = output["churn_probability"].map(_risk_category)
    output["retention_priority"] = (
        output["churn_probability"] * output["current_mrr"].fillna(0)
    ).round(2)
    output["model_version"] = "logistic_regression_v1"
    output["scored_at"] = datetime.now(timezone.utc)
    return output, metrics


def run(project: str | None = None) -> None:
    from include.ml.bq_utils import get_client, load_dataframe, table_ref

    client = get_client()
    project_id = project or client.project
    query = f"SELECT * FROM `{project_id}.retainiq_features.feat_customer_training`"
    df = client.query(query).to_dataframe()
    if df.empty:
        raise ValueError("No feature rows found for churn scoring")

    predictions, metrics = train_and_score(df)
    load_dataframe(client, predictions, "retainiq_ml", "churn_predictions")
    print(f"Churn metrics: {metrics}")
    print(f"Wrote {len(predictions)} predictions to {table_ref('retainiq_ml', 'churn_predictions')}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run RetainIQ churn prediction")
    parser.add_argument("--project", default=None)
    args = parser.parse_args()
    run(project=args.project)


if __name__ == "__main__":
    main()
