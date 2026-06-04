FROM quay.io/astronomer/astro-runtime:8.8.0

# Install Soda Core into an isolated virtual environment
RUN python -m venv soda_venv && source soda_venv/bin/activate && \
    pip install --no-cache-dir soda-core-bigquery==3.0.45 && \
    pip install --no-cache-dir soda-core-scientific==3.0.45 && deactivate

# Install dbt into an isolated virtual environment
RUN python -m venv dbt_venv && source dbt_venv/bin/activate && \
    pip install --no-cache-dir dbt-bigquery==1.5.3 && deactivate

# Install ML dependencies into an isolated virtual environment
RUN python -m venv ml_venv && source ml_venv/bin/activate && \
    pip install --no-cache-dir \
        scikit-learn==1.3.2 \
        pandas==2.1.4 \
        numpy==1.26.2 \
        google-cloud-bigquery==3.14.1 \
        db-dtypes==1.2.0 && deactivate
