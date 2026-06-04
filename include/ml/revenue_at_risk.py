"""Revenue-at-risk calculation for RetainIQ.

Author: Nitin Reddy Bommidi
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone

import pandas as pd



def compute_revenue_at_risk(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    result["monthly_revenue_at_risk"] = (
        result["churn_probability"] * result["current_mrr"].fillna(0)
    ).round(2)
    result["annual_revenue_at_risk"] = (result["monthly_revenue_at_risk"] * 12).round(2)
    result["calculated_at"] = datetime.now(timezone.utc)
    return result


def run(project: str | None = None) -> None:
    from include.ml.bq_utils import get_client, load_dataframe, table_ref

    client = get_client()
    project_id = project or client.project
    query = f"""
    SELECT
        cp.customer_id,
        cp.segment,
        cp.current_mrr,
        cp.churn_probability,
        cp.risk_category,
        cp.retention_priority,
        hs.health_score,
        hs.health_segment
    FROM `{project_id}.retainiq_ml.churn_predictions` cp
    LEFT JOIN `{project_id}.retainiq_ml.customer_health_scores` hs
        ON cp.customer_id = hs.customer_id
    """
    df = client.query(query).to_dataframe()
    if df.empty:
        raise ValueError("No churn predictions found for revenue-at-risk calculation")

    output = compute_revenue_at_risk(df)
    load_dataframe(client, output, "retainiq_ml", "revenue_at_risk")
    print(f"Wrote {len(output)} revenue-at-risk rows to {table_ref('retainiq_ml', 'revenue_at_risk')}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run RetainIQ revenue-at-risk engine")
    parser.add_argument("--project", default=None)
    args = parser.parse_args()
    run(project=args.project)


if __name__ == "__main__":
    main()
