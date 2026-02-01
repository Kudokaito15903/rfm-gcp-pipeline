"""
Save customer segments from ML model to BigQuery
This can be used as an alternative to saving directly from the notebook
"""
from google.cloud import bigquery
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def save_segments_to_bigquery(
    df: pd.DataFrame,
    project_id: str,
    dataset_id: str,
    table_id: str = "customer_segments"
):
    """
    Save customer segments DataFrame to BigQuery
    
    Args:
        df: DataFrame with columns: CustomerID, Recency, Frequency, Monetary, Cluster, Segment
        project_id: GCP project ID
        dataset_id: BigQuery dataset ID
        table_id: BigQuery table ID (default: customer_segments)
    """
    # Initialize BigQuery client
    client = bigquery.Client(project=project_id)
    
    # Define schema
    schema = [
        bigquery.SchemaField("CustomerID", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("Recency", "INTEGER", mode="NULLABLE"),
        bigquery.SchemaField("Frequency", "INTEGER", mode="NULLABLE"),
        bigquery.SchemaField("Monetary", "FLOAT", mode="NULLABLE"),
        bigquery.SchemaField("Cluster", "INTEGER", mode="NULLABLE"),
        bigquery.SchemaField("Segment", "STRING", mode="NULLABLE"),
    ]
    
    # Configure load job
    table_ref = f"{project_id}.{dataset_id}.{table_id}"
    job_config = bigquery.LoadJobConfig(
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        schema=schema
    )
    
    # Load DataFrame to BigQuery
    logger.info(f"Saving {len(df)} rows to {table_ref}")
    job = client.load_table_from_dataframe(df, table_ref, job_config=job_config)
    job.result()  # Wait for completion
    
    # Verify
    table = client.get_table(table_ref)
    logger.info(f"✓ Saved {table.num_rows} rows to {table_ref}")
    
    return table


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Save segments to BigQuery")
    parser.add_argument("--csv-file", required=True, help="CSV file with segments")
    parser.add_argument("--project-id", required=True, help="GCP project ID")
    parser.add_argument("--dataset-id", required=True, help="BigQuery dataset ID")
    parser.add_argument("--table-id", default="customer_segments", help="BigQuery table ID")
    
    args = parser.parse_args()
    
    # Read CSV
    df = pd.read_csv(args.csv_file)
    
    save_segments_to_bigquery(
        df=df,
        project_id=args.project_id,
        dataset_id=args.dataset_id,
        table_id=args.table_id
    )

