"""
Execute RFM features SQL query in BigQuery
"""
from google.cloud import bigquery
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def run_rfm_sql(
    project_id: str,
    dataset_id: str,
    sql_file_path: str = None
):
    """
    Run RFM features SQL query in BigQuery
    
    Args:
        project_id: GCP project ID
        dataset_id: BigQuery dataset ID
        sql_file_path: Path to SQL file (optional, uses default if not provided)
    """
    # Initialize BigQuery client
    client = bigquery.Client(project=project_id)
    
    # Read SQL file
    if sql_file_path is None:
        sql_file_path = Path(__file__).parent.parent / "sql" / "rfm_features.sql"
    
    with open(sql_file_path, "r") as f:
        sql_query = f.read()
    
    # Replace placeholders
    sql_query = sql_query.format(
        project_id=project_id,
        dataset_id=dataset_id
    )
    
    # Execute query
    logger.info(f"Running RFM features query in {project_id}.{dataset_id}")
    query_job = client.query(sql_query)
    query_job.result()  # Wait for completion
    
    # Check results
    table = client.get_table(f"{project_id}.{dataset_id}.rfm_features")
    logger.info(f"✓ Created rfm_features table with {table.num_rows} rows")
    
    return table


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Run RFM features SQL job")
    parser.add_argument("--project-id", required=True, help="GCP project ID")
    parser.add_argument("--dataset-id", required=True, help="BigQuery dataset ID")
    parser.add_argument("--sql-file", help="Path to SQL file (optional)")
    
    args = parser.parse_args()
    
    run_rfm_sql(
        project_id=args.project_id,
        dataset_id=args.dataset_id,
        sql_file_path=args.sql_file
    )


