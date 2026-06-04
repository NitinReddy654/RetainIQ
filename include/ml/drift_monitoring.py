"""Churn and health score drift monitoring for RetainIQ.

Author: Nitin Reddy Bommidi
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone

import pandas as pd



def compute_drift(current: pd.DataFrame, baseline: pd.DataFrame | None) -> pd.DataFrame:
    snapshot = {
        "snapshot_at": datetime.now(timezone.utc),
        "avg_churn_probability": round(current["churn_probability"].mean(), 4),
        "median_churn_probability": round(current["churn_probability"].median(), 4),
        "high_risk_customers": int((current["risk_category"].isin(["High", "Critical"])).sum()),
        "avg_health_score": round(current["health_score"].mean(), 2) if "health_score" in current else None,
        "total_monthly_revenue_at_risk": round(current["monthly_revenue_at_risk"].sum(), 2)
        if "monthly_revenue_at_risk" in current
        else None,
    }

    if baseline is not None and not baseline.empty:
        snapshot["churn_probability_drift"] = round(
            snapshot["avg_churn_probability"] - baseline["avg_churn_probability"].iloc[0], 4
        )
        if snapshot["avg_health_score"] is not None and "avg_health_score" in baseline:
            snapshot["health_score_drift"] = round(
                snapshot["avg_health_score"] - baseline["avg_health_score"].iloc[0], 2
            )
        else:
            snapshot["health_score_drift"] = None
    else:
        snapshot["churn_probability_drift"] = 0.0
        snapshot["health_score_drift"] = 0.0

    return pd.DataFrame([snapshot])


def run(project: str | None = None) -> None:
    from include.ml.bq_utils import get_client, load_dataframe, table_ref

    client = get_client()
    project_id = project or client.project

    current_query = f"""
    SELECT
        cp.customer_id,
        cp.churn_probability,
        cp.risk_category,
        hs.health_score,
        rar.monthly_revenue_at_risk
    FROM `{project_id}.retainiq_ml.churn_predictions` cp
    LEFT JOIN `{project_id}.retainiq_ml.customer_health_scores` hs
        ON cp.customer_id = hs.customer_id
    LEFT JOIN `{project_id}.retainiq_ml.revenue_at_risk` rar
        ON cp.customer_id = rar.customer_id
    """
    current = client.query(current_query).to_dataframe()
    if current.empty:
        raise ValueError("No current predictions available for drift monitoring")

    baseline_query = f"""
    SELECT *
    FROM `{project_id}.retainiq_marts.monitoring_drift_snapshots`
    ORDER BY snapshot_at DESC
    LIMIT 1
    """
    try:
        baseline = client.query(baseline_query).to_dataframe()
    except Exception:
        baseline = None

    drift = compute_drift(current, baseline)
    load_dataframe(client, drift, "retainiq_marts", "monitoring_drift_snapshots", write_disposition="WRITE_APPEND")
    print(f"Appended drift snapshot to {table_ref('retainiq_marts', 'monitoring_drift_snapshots')}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run RetainIQ drift monitoring")
    parser.add_argument("--project", default=None)
    args = parser.parse_args()
    run(project=args.project)


if __name__ == "__main__":
    main()
