terraform {
  required_version = ">= 1.5.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "5.5.0"
    }
  }
}

provider "google" {
  credentials = file(var.credentials_file)
  project     = var.project_id
  region      = var.region
}

resource "google_storage_bucket" "retainiq_raw" {
  name          = var.gcs_bucket_name
  location      = var.location
  force_destroy = var.force_destroy

  uniform_bucket_level_access = true

  versioning {
    enabled = true
  }

  lifecycle_rule {
    condition {
      age = 90
    }
    action {
      type = "Delete"
    }
  }
}

resource "google_bigquery_dataset" "retainiq_raw" {
  dataset_id = "retainiq_raw"
  location   = var.location
}

resource "google_bigquery_dataset" "retainiq_staging" {
  dataset_id = "retainiq_staging"
  location   = var.location
}

resource "google_bigquery_dataset" "retainiq_features" {
  dataset_id = "retainiq_features"
  location   = var.location
}

resource "google_bigquery_dataset" "retainiq_marts" {
  dataset_id = "retainiq_marts"
  location   = var.location
}

resource "google_bigquery_dataset" "retainiq_ml" {
  dataset_id = "retainiq_ml"
  location   = var.location
}
