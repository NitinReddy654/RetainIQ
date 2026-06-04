"""Retention recommendation business rules for RetainIQ.

Maps customer signals to prescriptive retention actions using rule-based
decision logic over existing platform outputs.

Author: Nitin Reddy Bommidi
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import pandas as pd

VALID_PRIORITIES = {"Critical", "High", "Medium", "Low"}
VALID_CONFIDENCE = {"High", "Medium", "Low"}

# Expected recovery rates by action type (decision-support estimates, not guarantees)
RECOVERY_RATES = {
    "Executive Outreach Campaign": 0.65,
    "Product Onboarding Campaign": 0.55,
    "Customer Success Intervention": 0.60,
    "Re-engagement Campaign": 0.50,
    "Proactive Health Check": 0.45,
    "Support Recovery Program": 0.52,
    "Feature Adoption Workshop": 0.48,
    "Strategic Account Review": 0.70,
    "Billing Flexibility Offer": 0.40,
    "Loyalty Retention Program": 0.58,
    "Standard Retention Monitoring": 0.25,
}


@dataclass(frozen=True)
class RecommendationStrategy:
    name: str
    priority_weight: int
    recovery_rate: float
    matcher: Callable[[dict], bool]
    reason_builder: Callable[[dict], list[str]]


def _annual_risk(row: dict) -> float:
    return float(row.get("annual_revenue_at_risk") or row.get("monthly_revenue_at_risk", 0) * 12)


def _pct(value: float) -> str:
    return f"{abs(value) * 100:.0f}%"


def _build_strategies() -> list[RecommendationStrategy]:
    return [
        RecommendationStrategy(
            name="Executive Outreach Campaign",
            priority_weight=100,
            recovery_rate=RECOVERY_RATES["Executive Outreach Campaign"],
            matcher=lambda r: r["churn_probability"] >= 0.55 and _annual_risk(r) >= 5000,
            reason_builder=lambda r: [
                f"Elevated churn probability ({r['churn_probability']:.0%})",
                f"High ARR contribution (${_annual_risk(r):,.0f} at risk)",
            ],
        ),
        RecommendationStrategy(
            name="Product Onboarding Campaign",
            priority_weight=90,
            recovery_rate=RECOVERY_RATES["Product Onboarding Campaign"],
            matcher=lambda r: r["churn_probability"] >= 0.45 and r["products_adopted"] <= 2,
            reason_builder=lambda r: [
                f"Churn probability at {r['churn_probability']:.0%}",
                f"Low feature adoption ({int(r['products_adopted'])} products adopted)",
            ],
        ),
        RecommendationStrategy(
            name="Customer Success Intervention",
            priority_weight=88,
            recovery_rate=RECOVERY_RATES["Customer Success Intervention"],
            matcher=lambda r: 0.35 <= r["churn_probability"] < 0.75 and r["high_priority_tickets"] >= 2,
            reason_builder=lambda r: [
                "Moderate churn risk with support friction",
                f"{int(r['high_priority_tickets'])} support escalations",
            ],
        ),
        RecommendationStrategy(
            name="Re-engagement Campaign",
            priority_weight=85,
            recovery_rate=RECOVERY_RATES["Re-engagement Campaign"],
            matcher=lambda r: r["session_trend_pct"] <= -0.15,
            reason_builder=lambda r: [
                f"{_pct(r['session_trend_pct'])} decline in product usage",
                "Engagement trend indicates disengagement",
            ],
        ),
        RecommendationStrategy(
            name="Proactive Health Check",
            priority_weight=75,
            recovery_rate=RECOVERY_RATES["Proactive Health Check"],
            matcher=lambda r: r["health_score"] < 55 and r["subscription_status"] == "active",
            reason_builder=lambda r: [
                f"Customer health score is {r['health_score']:.0f}/100",
                "Active subscription with deteriorating health signals",
            ],
        ),
        RecommendationStrategy(
            name="Support Recovery Program",
            priority_weight=82,
            recovery_rate=RECOVERY_RATES["Support Recovery Program"],
            matcher=lambda r: r["churn_probability"] >= 0.40 and r["avg_satisfaction_score"] <= 2.5,
            reason_builder=lambda r: [
                f"Support satisfaction score is {r['avg_satisfaction_score']:.1f}/5",
                "Service recovery may reduce churn likelihood",
            ],
        ),
        RecommendationStrategy(
            name="Feature Adoption Workshop",
            priority_weight=78,
            recovery_rate=RECOVERY_RATES["Feature Adoption Workshop"],
            matcher=lambda r: 0.30 <= r["churn_probability"] < 0.60 and r["products_adopted"] <= 3,
            reason_builder=lambda r: [
                "Moderate churn risk with limited product breadth",
                f"Only {int(r['products_adopted'])} modules in active use",
            ],
        ),
        RecommendationStrategy(
            name="Strategic Account Review",
            priority_weight=95,
            recovery_rate=RECOVERY_RATES["Strategic Account Review"],
            matcher=lambda r: r["risk_category"] == "Critical" and r["segment"] == "Enterprise",
            reason_builder=lambda r: [
                "Critical-risk enterprise account",
                f"${_annual_risk(r):,.0f} ARR exposure requires executive alignment",
            ],
        ),
        RecommendationStrategy(
            name="Billing Flexibility Offer",
            priority_weight=70,
            recovery_rate=RECOVERY_RATES["Billing Flexibility Offer"],
            matcher=lambda r: 0.30 <= r["churn_probability"] < 0.55 and r["has_cancelled_subscription"] == 0,
            reason_builder=lambda r: [
                "Moderate churn risk without cancellation history",
                "Payment or contract flexibility may reduce downgrade pressure",
            ],
        ),
        RecommendationStrategy(
            name="Loyalty Retention Program",
            priority_weight=72,
            recovery_rate=RECOVERY_RATES["Loyalty Retention Program"],
            matcher=lambda r: r["tenure_days"] >= 365 and r["session_trend_pct"] <= -0.10,
            reason_builder=lambda r: [
                f"Long-tenured customer ({int(r['tenure_days'])} days)",
                f"{_pct(r['session_trend_pct'])} usage decline despite tenure",
            ],
        ),
    ]


STRATEGIES = _build_strategies()


def assign_priority(row: dict, strategy_weight: int) -> str:
    annual_risk = _annual_risk(row)
    if row["churn_probability"] >= 0.75 and annual_risk >= 10000:
        return "Critical"
    if row["churn_probability"] >= 0.55 or annual_risk >= 5000 or strategy_weight >= 90:
        return "High"
    if row["churn_probability"] >= 0.35 or row["health_score"] < 60:
        return "Medium"
    return "Low"


def assign_confidence(reason_count: int, row: dict) -> str:
    signal_count = reason_count
    if row["churn_probability"] >= 0.55:
        signal_count += 1
    if _annual_risk(row) >= 5000:
        signal_count += 1
    if row["session_trend_pct"] <= -0.15:
        signal_count += 1
    if signal_count >= 4:
        return "High"
    if signal_count >= 2:
        return "Medium"
    return "Low"


def estimate_revenue_recovery(row: dict, recovery_rate: float) -> float:
    annual_risk = _annual_risk(row)
    recovery = annual_risk * recovery_rate
    return round(min(recovery, annual_risk), 2)


def select_recommendation(row: dict) -> dict:
    """Select the best matching retention recommendation for a customer."""
    normalized = {
        **row,
        "session_trend_pct": float(row.get("session_trend_pct") or 0),
        "products_adopted": int(row.get("products_adopted") or 0),
        "high_priority_tickets": int(row.get("high_priority_tickets") or 0),
        "avg_satisfaction_score": float(row.get("avg_satisfaction_score") or 3),
        "tenure_days": int(row.get("tenure_days") or 0),
        "has_cancelled_subscription": int(row.get("has_cancelled_subscription") or 0),
        "health_score": float(row.get("health_score") or 0),
        "churn_probability": float(row.get("churn_probability") or 0),
        "subscription_status": row.get("subscription_status") or "active",
        "risk_category": row.get("risk_category") or "Low",
        "segment": row.get("segment") or "Unknown",
    }

    matches = [s for s in STRATEGIES if s.matcher(normalized)]
    if matches:
        strategy = max(matches, key=lambda s: (s.priority_weight, s.recovery_rate))
    else:
        strategy = RecommendationStrategy(
            name="Standard Retention Monitoring",
            priority_weight=10,
            recovery_rate=RECOVERY_RATES["Standard Retention Monitoring"],
            matcher=lambda _: True,
            reason_builder=lambda r: [
                "Baseline retention monitoring recommended",
                f"Current churn probability is {r['churn_probability']:.0%}",
            ],
        )

    reasons = strategy.reason_builder(normalized)
    if normalized["health_score"] < 50 and "health score" not in " ".join(reasons).lower():
        reasons.append(f"Customer health score is {normalized['health_score']:.0f}/100")
    if normalized["high_priority_tickets"] >= 3 and "support" not in " ".join(reasons).lower():
        reasons.append(f"{normalized['high_priority_tickets']} support escalations")

    priority = assign_priority(normalized, strategy.priority_weight)
    confidence = assign_confidence(len(reasons), normalized)
    annual_risk = _annual_risk(normalized)

    return {
        "customer_id": normalized["customer_id"],
        "segment": normalized["segment"],
        "churn_probability": round(normalized["churn_probability"], 4),
        "customer_health_score": round(normalized["health_score"], 2),
        "revenue_at_risk": round(annual_risk, 2),
        "recommendation": strategy.name,
        "recommendation_reason": "; ".join(reasons),
        "priority": priority,
        "confidence_level": confidence,
        "estimated_revenue_recovery": estimate_revenue_recovery(normalized, strategy.recovery_rate),
    }


def generate_recommendations(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        raise ValueError("No customer records available for recommendation generation")

    records = [select_recommendation(row._asdict() if hasattr(row, "_asdict") else row.to_dict()) for _, row in df.iterrows()]
    output = pd.DataFrame(records)
    invalid_priority = set(output["priority"]) - VALID_PRIORITIES
    if invalid_priority:
        raise ValueError(f"Invalid priority values generated: {invalid_priority}")
    invalid_confidence = set(output["confidence_level"]) - VALID_CONFIDENCE
    if invalid_confidence:
        raise ValueError(f"Invalid confidence values generated: {invalid_confidence}")
    return output
