# RetainIQ Architecture

Author: Nitin Reddy Bommidi

## Overview

RetainIQ is a medallion-style ELT platform for customer retention intelligence. Airflow orchestrates ingestion, validation, transformation, ML scoring, and dashboard-ready marts.

## Layers

1. **Raw** - CSV landing in GCS, loaded to BigQuery `retainiq_raw`
2. **Staging** - cleaned views in `retainiq_staging`
3. **Transform** - Kimball dimensions and facts in `retainiq_staging` (transform schema)
4. **Features** - reusable analytics features in `retainiq_features`
5. **ML** - health scores, churn predictions, revenue-at-risk, retention recommendations in `retainiq_ml`
6. **Marts** - executive and operational tables in `retainiq_marts`

## Retention Recommendation Engine

After revenue-at-risk scoring, the recommendation engine applies business rules over existing ML and feature outputs to produce prescriptive actions in `retainiq_ml.retention_recommendations`, exposed via `mart_retention_recommendations`.

Each recommendation includes action, priority, confidence, rationale, and estimated revenue recovery. These outputs support decision intelligence but are not guaranteed outcomes.

## Orchestration

- `retention_intelligence_pipeline` - main end-to-end workflow
- `churn_drift_monitoring` - daily drift snapshots

## Quality Gates

Soda Core scans run after raw load, staging/transform, features, and marts. Failures halt downstream tasks.

## Isolation Pattern

- `soda_venv` - data quality scans
- `dbt_venv` - dbt transformations via Cosmos
- `ml_venv` - scikit-learn scoring and recommendation jobs
