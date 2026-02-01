# RFM Customer Segmentation Pipeline on GCP

Pipeline phân tích RFM (Recency, Frequency, Monetary) để phân khúc khách hàng trên Google Cloud Platform.

## Kiến trúc

```
Raw Data (CSV) → Cloud Storage → BigQuery (orders_raw) 
    → BigQuery SQL (rfm_features) → Vertex AI (K-Means/KNN) 
    → BigQuery (customer_segments) → Looker Studio
```

## Cấu trúc Project

```
rfm-gcp-pipeline/
├── pipeline/              # Python scripts
│   ├── upload_to_gcs.py          # Upload CSV to Cloud Storage
│   ├── load_gcs_to_bq.py         # Load GCS to BigQuery
│   ├── run_rfm_job.py            # Execute RFM SQL
│   └── save_segments_to_bq.py    # Save ML results to BigQuery
├── sql/                   # SQL queries
│   ├── rfm_features.sql          # RFM features calculation
│   └── dashboard_queries.sql     # Looker Studio queries
├── ml/                    # Machine Learning
│   └── rfm_clustering.ipynb      # Vertex AI Notebook
├── dags/                  # Airflow DAGs
│   └── rfm_pipeline_dag.py       # Main pipeline DAG
├── data/                  # Data files
│   └── raw/
│       └── OnlineRetail.csv
├── config/                # Configuration
│   └── config.yaml
├── requirements.txt       # Python dependencies
└── README.md
```

## Setup

### 1. Cài đặt Dependencies

```bash
pip install -r requirements.txt
```

### 2. Cấu hình GCP

1. Tạo GCP project và enable các APIs:
   - BigQuery API
   - Cloud Storage API
   - Vertex AI API

2. Tạo service account và download key:
```bash
gcloud iam service-accounts create rfm-pipeline-sa
gcloud projects add-iam-policy-binding PROJECT_ID \
    --member="serviceAccount:rfm-pipeline-sa@PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/bigquery.admin"
gcloud projects add-iam-policy-binding PROJECT_ID \
    --member="serviceAccount:rfm-pipeline-sa@PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/storage.admin"
```

3. Set environment variables:
```bash
export GOOGLE_APPLICATION_CREDENTIALS="path/to/service-account-key.json"
export GCP_PROJECT_ID="your-project-id"
export BQ_DATASET_ID="your-dataset-id"
export GCS_BUCKET_NAME="your-bucket-name"
```

### 3. Cập nhật Configuration

Chỉnh sửa `config/config.yaml` với thông tin project của bạn.

## Sử dụng

### 1. Upload Data lên Cloud Storage

```bash
python pipeline/upload_to_gcs.py \
    --local-file data/raw/OnlineRetail.csv \
    --bucket your-bucket-name \
    --gcs-path data/raw/OnlineRetail.csv \
    --project-id your-project-id
```

### 2. Load Data vào BigQuery

```bash
python pipeline/load_gcs_to_bq.py \
    --gcs-uri gs://your-bucket/data/raw/OnlineRetail.csv \
    --project-id your-project-id \
    --dataset-id your-dataset-id \
    --table-id orders_raw
```

### 3. Tính RFM Features

```bash
python pipeline/run_rfm_job.py \
    --project-id your-project-id \
    --dataset-id your-dataset-id
```

### 4. Chạy ML Clustering

1. Upload notebook `ml/rfm_clustering.ipynb` lên Vertex AI Workbench
2. Cập nhật PROJECT_ID và DATASET_ID trong notebook
3. Chạy tất cả cells
4. Kết quả sẽ được lưu vào `customer_segments` table

### 5. Chạy Airflow DAG

1. Setup Airflow environment (Cloud Composer hoặc local)
2. Copy DAG file vào Airflow dags folder
3. Set Airflow Variables:
   - `GCP_PROJECT_ID`
   - `BQ_DATASET_ID`
   - `GCS_BUCKET_NAME`
4. Trigger DAG từ Airflow UI

## BigQuery Tables

### orders_raw
Raw transaction data từ CSV file.

### rfm_features
RFM metrics và scores cho mỗi customer:
- `Recency`: Số ngày từ lần mua cuối
- `Frequency`: Số lượng đơn hàng
- `Monetary`: Tổng giá trị đơn hàng
- `R_Score`, `F_Score`, `M_Score`: Scores từ 1-5
- `RFM_Score`: Combined score (e.g., "555")

### customer_segments
Kết quả phân khúc từ ML model:
- `CustomerID`
- `Recency`, `Frequency`, `Monetary`
- `Cluster`: Cluster ID từ K-Means
- `Segment`: Segment name (Champions, Loyal Customers, etc.)

## Looker Studio Dashboard

Sử dụng các queries trong `sql/dashboard_queries.sql` để tạo dashboard trong Looker Studio:
- Customer Segments Overview
- Segment Distribution
- RFM Score Distribution
- Top Customers
- Monthly Trends
- Segment Performance Metrics

## Customer Segments

- **Champions**: High recency, frequency, và monetary
- **Loyal Customers**: Regular customers với good value
- **Potential Loyalists**: Recent customers với potential
- **At Risk**: Không mua trong thời gian dài
- **New Customers**: Khách hàng mới
- **Need Attention**: Cần chăm sóc đặc biệt

## Notes

- Điều chỉnh RFM thresholds trong `sql/rfm_features.sql` và `config/config.yaml` theo business requirements
- Số lượng clusters có thể được điều chỉnh trong notebook dựa trên elbow method
- Pipeline có thể được schedule chạy hàng ngày/tuần qua Airflow

