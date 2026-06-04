"""Tests for RetainIQ retention recommendation engine."""

import pandas as pd
import pytest

from include.ml.recommendation_engine import (
    STRATEGIES,
    assign_confidence,
    assign_priority,
    estimate_revenue_recovery,
    generate_recommendations,
    select_recommendation,
)


def _base_row(**overrides):
    row = {
        "customer_id": "CUST-00001",
        "segment": "Mid-Market",
        "churn_probability": 0.47,
        "risk_category": "Medium",
        "health_score": 62,
        "monthly_revenue_at_risk": 1033.33,
        "annual_revenue_at_risk": 12400.0,
        "session_trend_pct": -0.47,
        "products_adopted": 2,
        "total_tickets": 4,
        "high_priority_tickets": 3,
        "avg_satisfaction_score": 2.8,
        "tenure_days": 420,
        "has_cancelled_subscription": 0,
        "subscription_status": "active",
    }
    row.update(overrides)
    return row


def test_at_least_ten_strategies_defined():
    assert len(STRATEGIES) >= 10


def test_executive_outreach_for_high_churn_high_arr():
    row = _base_row(churn_probability=0.72, annual_revenue_at_risk=15000)
    result = select_recommendation(row)
    assert result["recommendation"] == "Executive Outreach Campaign"
    assert result["priority"] in {"Critical", "High"}


def test_product_onboarding_for_low_adoption():
    row = _base_row(churn_probability=0.50, products_adopted=1, annual_revenue_at_risk=2000)
    result = select_recommendation(row)
    assert result["recommendation"] == "Product Onboarding Campaign"


def test_reengagement_for_declining_usage():
    row = _base_row(
        churn_probability=0.25,
        session_trend_pct=-0.30,
        products_adopted=4,
        annual_revenue_at_risk=1000,
        high_priority_tickets=0,
    )
    result = select_recommendation(row)
    assert result["recommendation"] == "Re-engagement Campaign"
    assert "decline in product usage" in result["recommendation_reason"]


def test_priority_assignment_critical():
    row = _base_row(churn_probability=0.80, annual_revenue_at_risk=12000)
    assert assign_priority(row, strategy_weight=100) == "Critical"


def test_revenue_recovery_capped_at_risk():
    row = _base_row(annual_revenue_at_risk=10000)
    recovery = estimate_revenue_recovery(row, recovery_rate=0.80)
    assert recovery == 8000.0
    assert recovery <= row["annual_revenue_at_risk"]


def test_confidence_increases_with_signals():
    row = _base_row(churn_probability=0.70, session_trend_pct=-0.25, annual_revenue_at_risk=8000)
    assert assign_confidence(2, row) in {"Medium", "High"}


def test_generate_recommendations_dataframe():
    df = pd.DataFrame(
        [
            _base_row(customer_id="CUST-00001"),
            _base_row(customer_id="CUST-00002", churn_probability=0.20, session_trend_pct=0.05, products_adopted=5),
        ]
    )
    output = generate_recommendations(df)
    assert len(output) == 2
    assert output["recommendation"].notnull().all()
    assert set(output["priority"]).issubset({"Critical", "High", "Medium", "Low"})
    assert (output["estimated_revenue_recovery"] >= 0).all()
    assert (output["estimated_revenue_recovery"] <= output["revenue_at_risk"]).all()


def test_generate_recommendations_empty_raises():
    with pytest.raises(ValueError, match="No customer records"):
        generate_recommendations(pd.DataFrame())


def test_low_risk_customer_gets_monitoring_fallback():
    row = _base_row(
        churn_probability=0.10,
        session_trend_pct=0.05,
        products_adopted=5,
        high_priority_tickets=0,
        annual_revenue_at_risk=500,
        health_score=85,
    )
    result = select_recommendation(row)
    assert result["recommendation"] == "Standard Retention Monitoring"
    assert result["priority"] == "Low"
