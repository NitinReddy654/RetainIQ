"""Shared BigQuery helpers for RetainIQ ML jobs."""

from __future__ import annotations

import os
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from google.cloud import bigquery


def get_client() -> "bigquery.Client":
    from google.cloud import bigquery

    key_path = os.getenv("GCP_SERVICE_ACCOUNT_KEY", "/usr/local/airflow/include/gcp/service_account.json")
    if Path(key_path).exists():
        return bigquery.Client.from_service_account_json(key_path)
    return bigquery.Client(project=os.getenv("GCP_PROJECT_ID"))


def project_id() -> str:
    return os.getenv("GCP_PROJECT_ID", "your-gcp-project-id")


def table_ref(dataset: str, table: str) -> str:
    return f"{project_id()}.{dataset}.{table}"


def load_dataframe(
    client: Any,
    df,
    dataset: str,
    table: str,
    write_disposition: str = "WRITE_TRUNCATE",
) -> None:
    from google.cloud import bigquery

    job_config = bigquery.LoadJobConfig(write_disposition=write_disposition, autodetect=True)
    client.load_table_from_dataframe(df, table_ref(dataset, table), job_config=job_config).result()
