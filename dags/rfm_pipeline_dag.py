"""
Airflow DAG for RFM Customer Segmentation Pipeline

This DAG orchestrates the complete pipeline:
1. Upload CSV to Cloud Storage
2. Load from GCS to BigQuery (orders_raw)
3. Run RFM features SQL (rfm_features)
4. Run ML clustering (Vertex AI Notebook)
5. Results saved to BigQuery (customer_segments)
"""
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator
from airflow.providers.google.cloud.operators.bigquery import BigQueryExecuteQueryOperator
from airflow.providers.google.cloud.transfers.gcs_to_bigquery import GCSToBigQueryOperator
from datetime import datetime, timedelta
import os

# Default arguments
default_args = {
    'owner': 'data-engineering',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# DAG definition
dag = DAG(
    'rfm_customer_segmentation_pipeline',
    default_args=default_args,
    description='RFM Customer Segmentation Pipeline on GCP',
    schedule_interval=timedelta(days=1),  # Run daily
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=['rfm', 'customer-segmentation', 'gcp'],
)

# Configuration (set these as Airflow Variables or in environment)
PROJECT_ID = os.getenv('GCP_PROJECT_ID', 'your-project-id')
DATASET_ID = os.getenv('BQ_DATASET_ID', 'your-dataset-id')
BUCKET_NAME = os.getenv('GCS_BUCKET_NAME', 'your-bucket-name')
GCS_PATH = 'data/raw/OnlineRetail.csv'
LOCAL_FILE_PATH = '/path/to/local/OnlineRetail.csv'  # Update this

# Task 1: Upload CSV to Cloud Storage
upload_to_gcs = BashOperator(
    task_id='upload_csv_to_gcs',
    bash_command=f"""
    python pipeline/upload_to_gcs.py \
        --local-file {LOCAL_FILE_PATH} \
        --bucket {BUCKET_NAME} \
        --gcs-path {GCS_PATH} \
        --project-id {PROJECT_ID}
    """,
    dag=dag,
)

# Task 2: Load from GCS to BigQuery
load_to_bigquery = GCSToBigQueryOperator(
    task_id='load_gcs_to_bigquery',
    bucket=BUCKET_NAME,
    source_objects=[GCS_PATH],
    destination_project_dataset_table=f'{PROJECT_ID}.{DATASET_ID}.orders_raw',
    source_format='CSV',
    skip_leading_rows=1,
    write_disposition='WRITE_TRUNCATE',
    schema_fields=[
        {'name': 'InvoiceNo', 'type': 'STRING', 'mode': 'NULLABLE'},
        {'name': 'StockCode', 'type': 'STRING', 'mode': 'NULLABLE'},
        {'name': 'Description', 'type': 'STRING', 'mode': 'NULLABLE'},
        {'name': 'Quantity', 'type': 'INTEGER', 'mode': 'NULLABLE'},
        {'name': 'InvoiceDate', 'type': 'STRING', 'mode': 'NULLABLE'},
        {'name': 'UnitPrice', 'type': 'FLOAT', 'mode': 'NULLABLE'},
        {'name': 'CustomerID', 'type': 'STRING', 'mode': 'NULLABLE'},
        {'name': 'Country', 'type': 'STRING', 'mode': 'NULLABLE'},
    ],
    dag=dag,
)

# Task 3: Run RFM Features SQL
run_rfm_sql = BashOperator(
    task_id='run_rfm_features_sql',
    bash_command=f"""
    python pipeline/run_rfm_job.py \
        --project-id {PROJECT_ID} \
        --dataset-id {DATASET_ID}
    """,
    dag=dag,
)

# Task 4: Run ML Clustering (Vertex AI Notebook)
# Note: This requires Vertex AI Workbench or you can use Vertex AI Pipeline
# For now, using a Python operator to trigger the notebook execution
run_ml_clustering = BashOperator(
    task_id='run_ml_clustering',
    bash_command=f"""
    # This would typically trigger a Vertex AI Notebook or Pipeline
    # For now, you can run the notebook manually or use Vertex AI SDK
    echo "ML Clustering should be run in Vertex AI Notebook: ml/rfm_clustering.ipynb"
    """,
    dag=dag,
)

# Define task dependencies
upload_to_gcs >> load_to_bigquery >> run_rfm_sql >> run_ml_clustering


