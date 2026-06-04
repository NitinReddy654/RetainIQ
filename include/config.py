"""RetainIQ configuration helpers for Airflow DAGs."""

import os
from pathlib import Path

PROJECT_ROOT = Path("/usr/local/airflow")
INCLUDE_ROOT = PROJECT_ROOT / "include"
DATASET_DIR = INCLUDE_ROOT / "dataset"
GCP_KEY_PATH = INCLUDE_ROOT / "gcp" / "service_account.json"

GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID", "your-gcp-project-id")
GCS_BUCKET = os.getenv("GCS_BUCKET", f"retainiq-raw-{GCP_PROJECT_ID}")
GCP_CONN_ID = "gcp"

BQ_DATASET_RAW = os.getenv("BQ_DATASET_RAW", "retainiq_raw")
BQ_DATASET_STAGING = os.getenv("BQ_DATASET_STAGING", "retainiq_staging")
BQ_DATASET_FEATURES = os.getenv("BQ_DATASET_FEATURES", "retainiq_features")
BQ_DATASET_MARTS = os.getenv("BQ_DATASET_MARTS", "retainiq_marts")
BQ_DATASET_ML = os.getenv("BQ_DATASET_ML", "retainiq_ml")

DEFAULT_ARGS = {
    "owner": "Nitin Reddy Bommidi",
    "retries": 2,
    "retry_delay": 300,
}

RAW_FILES = {
    "subscriptions": "raw_subscriptions.csv",
    "transactions": "raw_transactions.csv",
    "usage_events": "raw_usage_events.csv",
    "support_tickets": "raw_support_tickets.csv",
}
