"""Customer health scoring engine for RetainIQ.

Author: Nitin Reddy Bommidi
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone

import pandas as pd



FEATURE_QUERY = """
SELECT *
FROM `{project}.retainiq_features.feat_customer_training`
"""


def _normalize(series: pd.Series, invert: bool = False) -> pd.Series:
    min_val = series.min()
    max_val = series.max()
    if max_val == min_val:
        normalized = pd.Series(0.5, index=series.index)
    else:
        normalized = (series - min_val) / (max_val - min_val)
    return 1 - normalized if invert else normalized


def compute_health_scores(df: pd.DataFrame) -> pd.DataFrame:
    usage_score = _normalize(df["total_sessions"].fillna(0))
    engagement_score = _normalize(df["avg_weekly_sessions"].fillna(0))
    subscription_score = _normalize(df["current_mrr"].fillna(0))
    support_score = _normalize(df["high_priority_tickets"].fillna(0), invert=True)
    payment_score = _normalize(df["monetary_value"].fillna(0))

    health_score = (
        0.30 * usage_score
        + 0.25 * engagement_score
        + 0.20 * subscription_score
        + 0.15 * support_score
        + 0.10 * payment_score
    ) * 100

    result = df[["customer_id", "segment", "current_mrr"]].copy()
    result["health_score"] = health_score.round(2)
    result["health_segment"] = pd.cut(
        result["health_score"],
        bins=[-0.01, 40, 60, 80, 100],
        labels=["At Risk", "Needs Attention", "Stable", "Healthy"],
    ).astype(str)
    result["scored_at"] = datetime.now(timezone.utc)
    return result


def run(project: str | None = None) -> None:
    from include.ml.bq_utils import get_client, load_dataframe, table_ref

    client = get_client()
    project_id = project or client.project
    query = FEATURE_QUERY.format(project=project_id)
    df = client.query(query).to_dataframe()
    if df.empty:
        raise ValueError("No feature rows found for health scoring")

    scores = compute_health_scores(df)
    load_dataframe(client, scores, "retainiq_ml", "customer_health_scores")
    print(f"Wrote {len(scores)} health scores to {table_ref('retainiq_ml', 'customer_health_scores')}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run RetainIQ customer health scoring")
    parser.add_argument("--project", default=None)
    args = parser.parse_args()
    run(project=args.project)


if __name__ == "__main__":
    main()
