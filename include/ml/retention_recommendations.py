"""Retention recommendation pipeline for RetainIQ.

Author: Nitin Reddy Bommidi
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone

from include.ml.recommendation_engine import generate_recommendations


RECOMMENDATION_QUERY = """
SELECT
    rar.customer_id,
    rar.segment,
    rar.churn_probability,
    rar.risk_category,
    rar.health_score,
    rar.monthly_revenue_at_risk,
    rar.annual_revenue_at_risk,
    ft.session_trend_pct,
    ft.products_adopted,
    ft.total_tickets,
    ft.high_priority_tickets,
    ft.avg_satisfaction_score,
    ft.tenure_days,
    ft.has_cancelled_subscription,
    ft.subscription_status
FROM `{project}.retainiq_ml.revenue_at_risk` rar
LEFT JOIN `{project}.retainiq_features.feat_customer_training` ft
    ON rar.customer_id = ft.customer_id
"""


def run(project: str | None = None) -> None:
    from include.ml.bq_utils import get_client, load_dataframe, table_ref

    client = get_client()
    project_id = project or client.project
    query = RECOMMENDATION_QUERY.format(project=project_id)
    df = client.query(query).to_dataframe()
    if df.empty:
        raise ValueError("No revenue-at-risk records found for recommendation generation")

    recommendations = generate_recommendations(df)
    recommendations["generated_at"] = datetime.now(timezone.utc)
    load_dataframe(client, recommendations, "retainiq_ml", "retention_recommendations")
    print(
        f"Wrote {len(recommendations)} retention recommendations to "
        f"{table_ref('retainiq_ml', 'retention_recommendations')}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Run RetainIQ retention recommendation engine")
    parser.add_argument("--project", default=None)
    args = parser.parse_args()
    run(project=args.project)


if __name__ == "__main__":
    main()
