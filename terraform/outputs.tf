output "gcs_bucket_name" {
  value = google_storage_bucket.retainiq_raw.name
}

output "bigquery_datasets" {
  value = [
    google_bigquery_dataset.retainiq_raw.dataset_id,
    google_bigquery_dataset.retainiq_staging.dataset_id,
    google_bigquery_dataset.retainiq_features.dataset_id,
    google_bigquery_dataset.retainiq_marts.dataset_id,
    google_bigquery_dataset.retainiq_ml.dataset_id,
  ]
}
