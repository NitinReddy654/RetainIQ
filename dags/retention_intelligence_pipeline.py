"""RetainIQ — Customer Retention Intelligence Pipeline.

Author: Nitin Reddy Bommidi
"""

from datetime import datetime, timedelta

from airflow.decorators import dag, task
from airflow.models.baseoperator import chain
from airflow.providers.google.cloud.operators.bigquery import BigQueryCreateEmptyDatasetOperator
from airflow.providers.google.cloud.transfers.local_to_gcs import LocalFilesystemToGCSOperator
from astro import sql as aql
from astro.constants import FileType
from astro.files import File
from astro.sql.table import Metadata, Table
from cosmos.airflow.task_group import DbtTaskGroup
from cosmos.config import RenderConfig
from cosmos.constants import LoadMode

from include.config import (
    BQ_DATASET_RAW,
    DATASET_DIR,
    DEFAULT_ARGS,
    GCP_CONN_ID,
    GCP_PROJECT_ID,
    GCS_BUCKET,
    RAW_FILES,
)
from include.dbt_retention.cosmos_config import DBT_PROFILE_CONFIG, DBT_PROJECT_CONFIG


@dag(
    dag_id="retention_intelligence_pipeline",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    default_args=DEFAULT_ARGS,
    tags=["retainiq", "retention", "churn"],
    doc_md="""
    RetainIQ end-to-end retention intelligence pipeline.
    Ingests customer data, validates quality, transforms with dbt,
    scores health/churn, calculates revenue-at-risk, generates retention
    recommendations, and refreshes marts.
    """,
)
def retention_intelligence_pipeline():
    @task
    def generate_synthetic_data() -> dict:
        from include.data_generation.generate_synthetic_data import generate_all

        files = generate_all(DATASET_DIR)
        return {name: str(path) for name, path in files.items()}

    generated = generate_synthetic_data()

    upload_tasks = []
    for source_name, filename in RAW_FILES.items():
        upload_tasks.append(
            LocalFilesystemToGCSOperator(
                task_id=f"upload_{source_name}_to_gcs",
                src=f"/usr/local/airflow/include/dataset/{filename}",
                dst=f"raw/{filename}",
                bucket=GCS_BUCKET,
                gcp_conn_id=GCP_CONN_ID,
                mime_type="text/csv",
            )
        )

    create_raw_dataset = BigQueryCreateEmptyDatasetOperator(
        task_id="create_raw_dataset",
        dataset_id=BQ_DATASET_RAW,
        gcp_conn_id=GCP_CONN_ID,
    )

    load_tasks = []
    for source_name, filename in RAW_FILES.items():
        table_name = filename.replace(".csv", "")
        load_tasks.append(
            aql.load_file(
                task_id=f"load_{source_name}_to_bigquery",
                input_file=File(
                    f"gs://{GCS_BUCKET}/raw/{filename}",
                    conn_id=GCP_CONN_ID,
                    filetype=FileType.CSV,
                ),
                output_table=Table(
                    name=table_name,
                    conn_id=GCP_CONN_ID,
                    metadata=Metadata(schema=BQ_DATASET_RAW),
                ),
                use_native_support=False,
            )
        )

    @task.external_python(python="/usr/local/airflow/soda_venv/bin/python")
    def check_raw(scan_name="check_raw", checks_subpath="raw"):
        from include.soda.check_function import check

        return check(scan_name, checks_subpath)

    staging_transform = DbtTaskGroup(
        group_id="staging_and_transform",
        project_config=DBT_PROJECT_CONFIG,
        profile_config=DBT_PROFILE_CONFIG,
        render_config=RenderConfig(
            load_method=LoadMode.DBT_LS,
            select=["path:models/staging", "path:models/transform"],
        ),
    )

    @task.external_python(python="/usr/local/airflow/soda_venv/bin/python")
    def check_staging(scan_name="check_staging", checks_subpath="staging"):
        from include.soda.check_function import check

        return check(scan_name, checks_subpath)

    feature_generation = DbtTaskGroup(
        group_id="feature_generation",
        project_config=DBT_PROJECT_CONFIG,
        profile_config=DBT_PROFILE_CONFIG,
        render_config=RenderConfig(
            load_method=LoadMode.DBT_LS,
            select=["path:models/features"],
        ),
    )

    @task.external_python(python="/usr/local/airflow/soda_venv/bin/python")
    def check_features(scan_name="check_features", checks_subpath="features"):
        from include.soda.check_function import check

        return check(scan_name, checks_subpath)

    @task.external_python(python="/usr/local/airflow/ml_venv/bin/python")
    def score_customer_health():
        from include.ml.health_scoring import run

        run(project=GCP_PROJECT_ID)

    @task.external_python(python="/usr/local/airflow/ml_venv/bin/python")
    def score_churn_risk():
        from include.ml.churn_prediction import run

        run(project=GCP_PROJECT_ID)

    @task.external_python(python="/usr/local/airflow/ml_venv/bin/python")
    def calculate_revenue_at_risk():
        from include.ml.revenue_at_risk import run

        run(project=GCP_PROJECT_ID)

    @task.external_python(python="/usr/local/airflow/ml_venv/bin/python")
    def generate_retention_recommendations():
        from include.ml.retention_recommendations import run

        run(project=GCP_PROJECT_ID)

    mart_generation = DbtTaskGroup(
        group_id="mart_generation",
        project_config=DBT_PROJECT_CONFIG,
        profile_config=DBT_PROFILE_CONFIG,
        render_config=RenderConfig(
            load_method=LoadMode.DBT_LS,
            select=["path:models/marts"],
        ),
    )

    @task.external_python(python="/usr/local/airflow/soda_venv/bin/python")
    def check_marts(scan_name="check_marts", checks_subpath="marts"):
        from include.soda.check_function import check

        return check(scan_name, checks_subpath)

    @task.external_python(python="/usr/local/airflow/ml_venv/bin/python")
    def capture_drift_snapshot():
        from include.ml.drift_monitoring import run

        run(project=GCP_PROJECT_ID)

    chain(
        generated,
        upload_tasks,
        create_raw_dataset,
        load_tasks,
        check_raw(),
        staging_transform,
        check_staging(),
        feature_generation,
        check_features(),
        score_customer_health(),
        score_churn_risk(),
        calculate_revenue_at_risk(),
        generate_retention_recommendations(),
        mart_generation,
        check_marts(),
        capture_drift_snapshot(),
    )


retention_intelligence_pipeline()
