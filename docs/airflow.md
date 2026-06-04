# RetainIQ Airflow Guide

Author: Nitin Reddy Bommidi

## DAGs

### retention_intelligence_pipeline

End-to-end retention workflow:

1. Generate synthetic customer datasets
2. Upload to GCS
3. Load to BigQuery raw tables
4. Soda raw validation
5. dbt staging + transform
6. Soda staging validation
7. dbt feature mart
8. Soda feature validation
9. ML health scoring
10. ML churn prediction
11. Revenue-at-risk calculation
12. Retention recommendation generation
13. dbt marts
14. Soda mart validation
15. Drift snapshot

### churn_drift_monitoring

Daily scheduled drift monitoring for churn and health distributions.

## Local Development

```bash
astro dev start
astro dev pytest
```

## Retry Policy

All RetainIQ DAGs use 2 retries with 5-minute delay.
