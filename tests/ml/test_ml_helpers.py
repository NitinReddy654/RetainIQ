"""Unit tests for RetainIQ ML helpers."""

import pandas as pd

from include.ml.churn_prediction import _risk_category, train_and_score
from include.ml.health_scoring import compute_health_scores


def test_risk_category_bins():
    assert _risk_category(0.80) == "Critical"
    assert _risk_category(0.60) == "High"
    assert _risk_category(0.40) == "Medium"
    assert _risk_category(0.10) == "Low"


def test_health_score_range():
    df = pd.DataFrame(
        {
            "customer_id": ["C1", "C2"],
            "segment": ["SMB", "Enterprise"],
            "current_mrr": [100, 5000],
            "total_sessions": [10, 100],
            "avg_weekly_sessions": [2, 20],
            "high_priority_tickets": [0, 5],
            "monetary_value": [1000, 50000],
        }
    )
    scores = compute_health_scores(df)
    assert scores["health_score"].between(0, 100).all()
    assert "health_segment" in scores.columns


def test_churn_training_outputs():
    df = pd.DataFrame(
        {
            "customer_id": [f"C{i}" for i in range(20)],
            "segment": ["SMB"] * 20,
            "current_mrr": [500] * 20,
            "is_churned": [0, 1] * 10,
            "recency_days": list(range(20)),
            "frequency_days": list(range(20)),
            "monetary_value": list(range(20)),
            "total_sessions": list(range(20)),
            "avg_weekly_sessions": list(range(20)),
            "session_trend_pct": [0.1] * 20,
            "products_adopted": [2] * 20,
            "total_feature_actions": [10] * 20,
            "total_tickets": [1] * 20,
            "high_priority_tickets": [0] * 20,
            "avg_satisfaction_score": [4] * 20,
            "tenure_days": [100] * 20,
            "has_cancelled_subscription": [0] * 20,
        }
    )
    output, metrics = train_and_score(df)
    assert len(output) == 20
    assert "churn_probability" in output.columns
    assert output["churn_probability"].between(0, 1).all()
    assert metrics["auc"] is not None
