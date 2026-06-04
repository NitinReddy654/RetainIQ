from cosmos.config import ProfileConfig, ProjectConfig
from pathlib import Path

DBT_PROFILE_CONFIG = ProfileConfig(
    profile_name="retainiq",
    target_name="dev",
    profiles_yml_filepath=Path("/usr/local/airflow/include/dbt_retention/profiles.yml"),
)

DBT_PROJECT_CONFIG = ProjectConfig(
    dbt_project_path="/usr/local/airflow/include/dbt_retention/",
)
