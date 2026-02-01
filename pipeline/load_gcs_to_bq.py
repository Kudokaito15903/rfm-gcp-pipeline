"""
Load data from Google Cloud Storage to BigQuery
Creates orders_raw table in BigQuery
"""
from google.cloud import bigquery
from google.cloud.exceptions import NotFound
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_gcs_to_bigquery(
    gcs_uri: str,
    project_id: str,
    dataset_id: str,
    table_id: str = "orders_raw",
    schema: list = None
):
    """
    Load CSV data from GCS to BigQuery table
    
    Args:
        gcs_uri: GCS URI (gs://bucket/path/to/file.csv)
        project_id: GCP project ID
        dataset_id: BigQuery dataset ID
        table_id: BigQuery table ID (default: orders_raw)
        schema: Optional BigQuery schema (auto-detected if not provided)
    """
    # Initialize BigQuery client
    client = bigquery.Client(project=project_id)
    
    # Construct table reference
    table_ref = client.dataset(dataset_id).table(table_id)
    
    # Define schema for orders_raw table
    if schema is None:
        schema = [
            bigquery.SchemaField("InvoiceNo", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("StockCode", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("Description", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("Quantity", "INTEGER", mode="NULLABLE"),
            bigquery.SchemaField("InvoiceDate", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("UnitPrice", "FLOAT", mode="NULLABLE"),
            bigquery.SchemaField("CustomerID", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("Country", "STRING", mode="NULLABLE"),
        ]
    
    # Configure load job
    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.CSV,
        skip_leading_rows=1,  # Skip header row
        autodetect=False,
        schema=schema,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,  # Overwrite if exists
    )
    
    # Check if dataset exists, create if not
    try:
        client.get_dataset(dataset_id)
        logger.info(f"Dataset {dataset_id} already exists")
    except NotFound:
        logger.info(f"Creating dataset {dataset_id}")
        dataset = bigquery.Dataset(f"{project_id}.{dataset_id}")
        dataset.location = "US"  # Set your preferred location
        client.create_dataset(dataset, exists_ok=True)
    
    # Start load job
    logger.info(f"Loading {gcs_uri} into {project_id}.{dataset_id}.{table_id}")
    load_job = client.load_table_from_uri(
        gcs_uri,
        table_ref,
        job_config=job_config
    )
    
    # Wait for job to complete
    load_job.result()
    
    # Get table info
    table = client.get_table(table_ref)
    logger.info(f"✓ Loaded {table.num_rows} rows into {project_id}.{dataset_id}.{table_id}")
    
    return table


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Load GCS CSV to BigQuery")
    parser.add_argument("--gcs-uri", required=True, help="GCS URI (gs://bucket/path/file.csv)")
    parser.add_argument("--project-id", required=True, help="GCP project ID")
    parser.add_argument("--dataset-id", required=True, help="BigQuery dataset ID")
    parser.add_argument("--table-id", default="orders_raw", help="BigQuery table ID")
    
    args = parser.parse_args()
    
    load_gcs_to_bigquery(
        gcs_uri=args.gcs_uri,
        project_id=args.project_id,
        dataset_id=args.dataset_id,
        table_id=args.table_id
    )
