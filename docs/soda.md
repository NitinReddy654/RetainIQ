# RetainIQ Soda Data Quality Framework

Author: Nitin Reddy Bommidi

## Configuration

- `include/soda/configuration.yml`
- Checks organized by layer under `include/soda/checks/`

## Scan Layers

| Layer | Checks |
|-------|--------|
| Raw | row counts, required columns, duplicates |
| Staging | customer uniqueness, valid subscription status |
| Features | feature completeness, RFM ranges |
| Marts / ML | score ranges, revenue-at-risk bounds |

## Running Scans Locally

Scans are invoked from Airflow via `@task.external_python` using `soda_venv`.

## Soda Cloud

Optional integration via environment variables:

- `SODA_CLOUD_API_KEY_ID`
- `SODA_CLOUD_API_KEY_SECRET`

Do not commit credentials to source control.
