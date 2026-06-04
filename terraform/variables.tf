variable "project_id" {
  description = "GCP project ID"
  type        = string
}

variable "region" {
  description = "GCP region"
  type        = string
  default     = "us-central1"
}

variable "location" {
  description = "GCP location for BigQuery datasets and GCS bucket"
  type        = string
  default     = "US"
}

variable "gcs_bucket_name" {
  description = "GCS bucket name for raw data landing zone"
  type        = string
}

variable "credentials_file" {
  description = "Path to GCP service account JSON"
  type        = string
  default     = "account.json"
}

variable "force_destroy" {
  description = "Allow Terraform to delete non-empty bucket"
  type        = bool
  default     = false
}
