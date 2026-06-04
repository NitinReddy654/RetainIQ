# RetainIQ Metabase Dashboards

Author: Nitin Reddy Bommidi

Build these dashboards in Metabase after connecting to BigQuery.

## Executive Dashboard

**Purpose:** Leadership view of retention risk and revenue exposure.

Suggested questions:

```sql
SELECT * FROM `retainiq_marts.mart_retention_kpis`;
```

```sql
SELECT segment, total_monthly_revenue_at_risk, avg_churn_probability
FROM `retainiq_marts.mart_segment_revenue_at_risk`
ORDER BY total_monthly_revenue_at_risk DESC;
```

Cards:
- Total Monthly Revenue at Risk
- Churn Rate
- High-Risk Customer Count
- Average Customer Health Score
- **Potential Revenue Recoverable** (sum of `estimated_revenue_recovery`)
- **Top Recommendation Categories** (count by `recommendation`)

```sql
SELECT
  SUM(revenue_at_risk) AS total_revenue_at_risk,
  SUM(estimated_revenue_recovery) AS potential_revenue_recoverable
FROM `retainiq_marts.mart_retention_recommendations`;
```

```sql
SELECT recommendation, COUNT(*) AS account_count, SUM(estimated_revenue_recovery) AS recoverable_arr
FROM `retainiq_marts.mart_retention_recommendations`
GROUP BY recommendation
ORDER BY recoverable_arr DESC;
```

## Retention Action Dashboard

**Purpose:** Operational playbook for customer success and retention teams.

```sql
SELECT
  company_name,
  segment,
  churn_probability,
  customer_health_score,
  revenue_at_risk,
  recommendation,
  recommendation_reason,
  priority,
  estimated_revenue_recovery,
  confidence_level
FROM `retainiq_marts.mart_retention_recommendations`
WHERE priority IN ('Critical', 'High')
ORDER BY estimated_revenue_recovery DESC
LIMIT 50;
```

```sql
SELECT
  segment,
  recommendation,
  COUNT(*) AS customers,
  SUM(estimated_revenue_recovery) AS total_recoverable_arr
FROM `retainiq_marts.mart_retention_recommendations`
GROUP BY segment, recommendation
ORDER BY total_recoverable_arr DESC;
```

Cards:
- High-Priority Accounts
- Recommended Actions by Type
- Revenue Recovery Opportunities
- Customer Segments by Recommendation Category

**Disclaimer:** Recommendations are decision-support outputs and should not be treated as guaranteed business outcomes.

## Customer Intelligence Dashboard

**Purpose:** Account-level retention targeting for customer success teams.

```sql
SELECT company_name, segment, health_score, churn_probability, monthly_revenue_at_risk
FROM `retainiq_marts.mart_revenue_at_risk`
WHERE risk_category IN ('High', 'Critical')
ORDER BY monthly_revenue_at_risk DESC
LIMIT 25;
```

```sql
SELECT company_name, segment, retention_recommendation, campaign_priority
FROM `retainiq_marts.mart_retention_opportunities`
ORDER BY retention_priority DESC;
```

## Operations Dashboard

**Purpose:** Pipeline health, scoring coverage, and drift monitoring.

```sql
SELECT snapshot_at, avg_churn_probability, avg_health_score, churn_probability_drift, health_score_drift
FROM `retainiq_marts.monitoring_drift_snapshots`
ORDER BY snapshot_at DESC
LIMIT 30;
```

Cards:
- Latest Scoring Run Timestamp
- Drift Alert Threshold Breaches
- Feature Table Row Count
- Data Quality Gate Status from Airflow and Soda scan output
