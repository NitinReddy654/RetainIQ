"""RetainIQ — Churn Drift Monitoring DAG.

Author: Nitin Reddy Bommidi
"""

from datetime import datetime

from airflow.decorators import dag, task

from include.config import DEFAULT_ARGS, GCP_PROJECT_ID


@dag(
    dag_id="churn_drift_monitoring",
    start_date=datetime(2024, 1, 1),
    schedule="@daily",
    catchup=False,
    default_args=DEFAULT_ARGS,
    tags=["retainiq", "monitoring", "drift"],
    doc_md="""
    Scheduled drift monitoring for churn probability, health scores,
    and revenue-at-risk distributions.
    """,
)
def churn_drift_monitoring():
    @task.external_python(python="/usr/local/airflow/ml_venv/bin/python")
    def run_drift_monitoring():
        from include.ml.drift_monitoring import run

        run(project=GCP_PROJECT_ID)

    @task
    def publish_drift_summary():
        print("Drift monitoring completed. Review monitoring_drift_snapshots in BigQuery and Metabase Operations dashboard.")

    run_drift_monitoring() >> publish_drift_summary()


churn_drift_monitoring()
