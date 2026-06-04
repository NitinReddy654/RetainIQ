# RetainIQ - Customer Retention Intelligence Platform

**Author:** Nitin Reddy Bommidi

RetainIQ is an end-to-end retention intelligence platform for subscription businesses. It turns fragmented billing, subscription, product usage, and support signals into governed warehouse models, churn risk scores, revenue-at-risk calculations, prioritized retention recommendations, and dashboard-ready marts.

The project is built as a production-style data platform: Airflow orchestrates the workflow, BigQuery stores each modeled layer, dbt owns transformations and analytics contracts, Soda enforces data quality gates, Python/scikit-learn scores customer risk, Terraform provisions cloud infrastructure, and GitHub Actions validates the codebase.

---

## System Overview

Subscription teams often detect churn after revenue has already been lost. RetainIQ addresses that by creating a single retention intelligence layer that answers:

- Which customers are at risk of churn?
- How much MRR and ARR are exposed?
- Which behaviors signal declining engagement?
- Which customer segments carry the largest revenue risk?
- Which retention action should be prioritized for each account?

The platform produces executive, customer-success, and operations-ready marts from the same governed pipeline, so retention decisions are based on consistent data rather than separate reports or ad hoc scoring scripts.

---

## At a Glance

| Area | Implementation |
|------|----------------|
| Source domains | Subscriptions, transactions, usage events, support tickets |
| Warehouse | BigQuery datasets for raw, staging, features, ML, and marts |
| Transformations | 25 dbt SQL models across staging, dimensions, facts, features, and marts |
| Orchestration | Airflow DAG with ingestion, validation, dbt, ML scoring, recommendations, and drift monitoring |
| Data quality | Soda checks and dbt tests for completeness, uniqueness, valid ranges, and model contracts |
| ML layer | Customer health scoring, churn probability scoring, revenue-at-risk, and drift snapshots |
| Decision layer | 10 retention recommendation strategies with priority, confidence, rationale, and recovery estimates |
| Infrastructure | Terraform-managed GCS bucket and BigQuery datasets |
| Validation | Pytest suites, DAG import checks, Python compilation, dbt parsing, and CI validation |

---

## Architecture

```mermaid
flowchart TB
    airflow[Airflow Orchestration]

    subgraph ingestion[Ingestion Layer]
        sources[Subscription, Billing, Usage, and Support Events]
        gcs[GCS Raw Landing Zone]
        raw[BigQuery Raw Dataset]
    end

    subgraph warehouse[Warehouse Modeling]
        staging[dbt Staging Models]
        dimensional[Customer, Subscription, Product, and Date Dimensions]
        facts[Revenue, Usage, and Retention Facts]
        features[Customer Feature Mart]
    end

    subgraph quality[Quality and Governance]
        raw_checks[Soda Raw Source Checks]
        dbt_tests[dbt Schema Tests]
        feature_checks[Soda Feature Checks]
        mart_checks[Soda Mart Checks]
    end

    subgraph intelligence[Decision Intelligence]
        health[Customer Health Scoring]
        churn[Churn Probability Scoring]
        risk[Revenue-at-Risk Calculation]
        recommendations[Retention Recommendation Engine]
        drift[Daily Drift Snapshots]
    end

    subgraph serving[Serving Layer]
        marts[Executive and Operational Marts]
        dashboards[Metabase Dashboards]
    end

    airflow -. schedules .-> raw
    airflow -. coordinates .-> staging
    airflow -. triggers .-> health
    airflow -. refreshes .-> marts

    sources --> gcs --> raw --> raw_checks --> staging
    staging --> dimensional --> facts --> dbt_tests --> features --> feature_checks
    feature_checks --> health --> churn --> risk --> recommendations --> marts
    marts --> mart_checks --> dashboards
    marts --> drift

    classDef orchestration fill:#f3f4f6,stroke:#374151,stroke-width:1.5px,color:#111827;
    classDef storage fill:#eff6ff,stroke:#1d4ed8,stroke-width:1px,color:#111827;
    classDef quality fill:#ecfdf5,stroke:#047857,stroke-width:1px,color:#111827;
    classDef intelligence fill:#fff7ed,stroke:#c2410c,stroke-width:1px,color:#111827;
    classDef serving fill:#f5f3ff,stroke:#6d28d9,stroke-width:1px,color:#111827;

    class airflow orchestration;
    class sources,gcs,raw,staging,dimensional,facts,features storage;
    class raw_checks,dbt_tests,feature_checks,mart_checks quality;
    class health,churn,risk,recommendations,drift intelligence;
    class marts,dashboards serving;
```

### Pipeline Stages

1. Generate or ingest source-aligned customer event data.
2. Land raw files in GCS and load them into BigQuery raw tables.
3. Validate raw sources with Soda before transformations run.
4. Build dbt staging models, Kimball-style dimensions, and fact tables.
5. Create reusable customer features for analytics and ML scoring.
6. Score customer health, churn probability, and revenue-at-risk.
7. Generate account-level retention recommendations.
8. Publish executive and operational marts for dashboards.
9. Capture drift snapshots for monitoring churn and health distributions.

---

## Warehouse Model

RetainIQ follows a layered warehouse design so each transformation boundary has a clear purpose.

| Layer | Purpose | Example Models |
|-------|---------|----------------|
| Raw | Source-aligned landing tables | `raw_subscriptions`, `raw_transactions`, `raw_usage_events`, `raw_support_tickets` |
| Staging | Type cleanup and normalized source views | `stg_customers`, `stg_subscriptions`, `stg_usage_events` |
| Transform | Dimensional warehouse entities | `dim_customer`, `dim_subscription`, `fct_revenue`, `fct_usage` |
| Features | Reusable customer-level predictors | `feat_rfm`, `feat_engagement_trend`, `feat_customer_training` |
| ML | Scored customer intelligence outputs | `customer_health_scores`, `churn_predictions`, `revenue_at_risk` |
| Marts | Dashboard-ready business outputs | `mart_retention_kpis`, `mart_segment_revenue_at_risk`, `mart_retention_recommendations` |

---

## Analytics Outputs

| Output | Business Question Answered |
|--------|----------------------------|
| `mart_retention_kpis` | What is the current churn rate, health score, and revenue exposure? |
| `mart_churn_predictions` | Which customers have elevated churn probability? |
| `mart_customer_health` | Which accounts are healthy, stable, or deteriorating? |
| `mart_revenue_at_risk` | How much monthly and annual revenue is exposed by customer? |
| `mart_segment_revenue_at_risk` | Which customer segments carry the most revenue risk? |
| `mart_retention_opportunities` | Which accounts should customer success prioritize? |
| `mart_retention_recommendations` | What action should be taken, why, and with what priority? |

Dashboard SQL and card definitions are documented in [docs/dashboards.md](docs/dashboards.md).

---

## ML and Decision Intelligence

RetainIQ uses the feature mart as the contract between analytics engineering and scoring jobs.

### Customer Health Scoring

Health scores combine usage, engagement, subscription value, support friction, and payment behavior into a 0-100 customer health metric. Customers are assigned health segments for dashboarding and operational triage.

### Churn Prediction

The churn scoring job trains a batch scikit-learn classifier from `feat_customer_training` and writes:

- `churn_probability`
- `risk_category`
- `retention_priority`
- `model_version`
- `scored_at`

### Revenue at Risk

Revenue exposure is calculated from churn probability and current MRR:

```text
monthly_revenue_at_risk = churn_probability * current_mrr
annual_revenue_at_risk = monthly_revenue_at_risk * 12
```

### Retention Recommendation Engine

The recommendation engine converts risk signals into prescriptive account actions. Each recommendation includes:

- Recommended action
- Priority level
- Confidence level
- Business rationale
- Estimated revenue recovery

Implemented strategies include executive outreach, product onboarding, customer success intervention, support recovery, feature adoption workshops, billing flexibility offers, and strategic account reviews.

---

## Operational Controls

RetainIQ is designed around explicit operational controls rather than isolated scripts.

| Control | Implementation |
|---------|----------------|
| Workflow ordering | Airflow chains ingestion, validation, transformations, ML scoring, mart refreshes, and drift snapshots |
| Data quality gates | Soda scans run after raw, staging, feature, and mart layers; failed checks stop downstream tasks |
| Data contracts | dbt schema tests validate keys, uniqueness, not-null constraints, and model expectations |
| Dependency isolation | `soda_venv`, `dbt_venv`, and `ml_venv` isolate runtime dependencies inside the Astronomer image |
| Infrastructure as code | Terraform provisions the GCS raw zone and BigQuery datasets |
| Credential safety | GCP service account files are mounted locally and excluded from Git |
| CI enforcement | GitHub Actions runs syntax checks, unit tests, dbt parsing, and optional SQL linting |
| Monitoring | A scheduled Airflow DAG captures churn, health score, and revenue-at-risk drift snapshots |

---

## Technology Stack

| Layer | Technology |
|-------|------------|
| Orchestration | Apache Airflow, Astronomer Runtime |
| Transformation | dbt, Astronomer Cosmos |
| Warehouse | Google BigQuery |
| Object Storage | Google Cloud Storage |
| Data Quality | Soda Core, Soda Cloud |
| ML Scoring | Python, pandas, scikit-learn |
| BI | Metabase |
| Infrastructure | Terraform |
| Runtime | Docker, Docker Compose |
| Testing and CI | pytest, GitHub Actions |

---

## Repository Structure

```text
retainiq-retention-platform/
|-- dags/                          # Airflow DAGs
|-- include/
|   |-- config.py                  # Shared runtime configuration
|   |-- data_generation/           # Reproducible source event generator
|   |-- dataset/                   # Local generated source files, gitignored
|   |-- dbt_retention/             # dbt project
|   |-- gcp/                       # Local service account mount, gitignored
|   |-- ml/                        # Health, churn, revenue-at-risk, recommendations, drift
|   `-- soda/                      # Soda configuration and checks
|-- terraform/                     # GCS and BigQuery infrastructure
|-- tests/                         # Unit and DAG integrity tests
|-- docs/                          # Architecture, deployment, dbt, Soda, dashboard guides
|-- Dockerfile                     # Astronomer runtime with isolated dependency environments
|-- docker-compose.override.yml    # Metabase service for dashboarding
|-- requirements.txt               # Airflow runtime Python requirements
`-- packages.txt                   # System packages for Astro image builds
```

---

## Getting Started

### Prerequisites

- Docker Desktop
- Astronomer CLI
- Terraform 1.5+
- GCP project with BigQuery and GCS enabled
- GCP service account with BigQuery and GCS permissions

### Configure Environment

```bash
cp .env.example .env
cp /path/to/service-account.json include/gcp/service_account.json
```

Update `.env` with:

- `GCP_PROJECT_ID`
- `GCS_BUCKET`
- `GCP_SERVICE_ACCOUNT_KEY`
- `BQ_DATASET_*`
- `SODA_CLOUD_*` when Soda Cloud reporting is enabled

### Provision Cloud Resources

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
terraform init
terraform plan
terraform apply
```

Terraform provisions the GCS raw zone and BigQuery datasets:

- `retainiq_raw`
- `retainiq_staging`
- `retainiq_features`
- `retainiq_ml`
- `retainiq_marts`

### Start the Platform

```bash
astro dev start
docker compose -f docker-compose.override.yml up -d metabase
```

Airflow runs at `http://localhost:8080`.
Metabase runs at `http://localhost:3000`.

Trigger the main DAG:

```text
retention_intelligence_pipeline
```

---

## Validation

RetainIQ includes lightweight local checks, runtime validation, and CI coverage so the platform can be reviewed without manually inspecting every DAG, model, and scoring script.

### Local Checks

```bash
python -m pytest tests/data_generation tests/ml -q
python -m py_compile dags/*.py include/config.py include/soda/check_function.py include/data_generation/generate_synthetic_data.py include/ml/*.py
```

### Runtime Checks

Run dbt validation from the dbt environment or Astronomer runtime:

```bash
cd include/dbt_retention
dbt deps --profiles-dir .
dbt parse --profiles-dir .
dbt test --profiles-dir .
```

Run DAG integrity checks inside the Airflow runtime:

```bash
astro dev pytest tests/dags
```

GitHub Actions runs syntax checks, unit tests, dbt parsing, and optional SQL linting on push and pull request through [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

---

## Data Source Strategy

RetainIQ includes a deterministic, non-sensitive source event generator for development, CI, and repeatable pipeline validation. The generated files follow the same raw table contracts as production extracts, so subscription, transaction, product usage, and support data can be loaded through the same GCS-to-BigQuery path without changing downstream dbt, ML, or dashboard logic.

---

## Documentation

- [Architecture](docs/architecture.md)
- [Deployment Guide](docs/deployment.md)
- [Airflow Guide](docs/airflow.md)
- [dbt Guide](docs/dbt.md)
- [Soda Data Quality](docs/soda.md)
- [Dashboard Guide](docs/dashboards.md)

---

## License

MIT License. See [LICENSE](LICENSE).
