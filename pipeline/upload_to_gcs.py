"""
Script to upload CSV files from local to Google Cloud Storage
"""
import os
from google.cloud import storage
from pathlib import Path


def upload_csv_to_gcs(
    local_file_path: str,
    bucket_name: str,
    gcs_blob_name: str,
    project_id: str = None
):
    """
    Upload a CSV file to Google Cloud Storage
    
    Args:
        local_file_path: Path to local CSV file
        bucket_name: Name of GCS bucket
        gcs_blob_name: Destination path in GCS (e.g., 'data/raw/OnlineRetail.csv')
        project_id: GCP project ID (optional, uses default if not provided)
    """
    # Initialize GCS client
    if project_id:
        storage_client = storage.Client(project=project_id)
    else:
        storage_client = storage.Client()
    
    # Get bucket
    bucket = storage_client.bucket(bucket_name)
    
    # Create blob
    blob = bucket.blob(gcs_blob_name)
    
    # Upload file
    print(f"Uploading {local_file_path} to gs://{bucket_name}/{gcs_blob_name}")
    blob.upload_from_filename(local_file_path)
    
    print(f"✓ Successfully uploaded to gs://{bucket_name}/{gcs_blob_name}")
    return f"gs://{bucket_name}/{gcs_blob_name}"


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Upload CSV to GCS")
    parser.add_argument("--local-file", required=True, help="Local CSV file path")
    parser.add_argument("--bucket", required=True, help="GCS bucket name")
    parser.add_argument("--gcs-path", required=True, help="GCS destination path")
    parser.add_argument("--project-id", help="GCP project ID")
    
    args = parser.parse_args()
    
    upload_csv_to_gcs(
        local_file_path=args.local_file,
        bucket_name=args.bucket,
        gcs_blob_name=args.gcs_path,
        project_id=args.project_id
    )

