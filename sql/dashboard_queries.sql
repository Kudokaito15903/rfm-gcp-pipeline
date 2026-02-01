-- SQL queries for Looker Studio Dashboard
-- These queries can be used directly in Looker Studio or as views in BigQuery

-- 1. Customer Segments Overview
CREATE OR REPLACE VIEW `{project_id}.{dataset_id}.v_customer_segments_overview` AS
SELECT
  Segment,
  COUNT(DISTINCT CustomerID) AS CustomerCount,
  AVG(Recency) AS AvgRecency,
  AVG(Frequency) AS AvgFrequency,
  AVG(Monetary) AS AvgMonetary,
  SUM(Monetary) AS TotalRevenue
FROM
  `{project_id}.{dataset_id}.customer_segments`
GROUP BY
  Segment
ORDER BY
  TotalRevenue DESC;

-- 2. Segment Distribution
CREATE OR REPLACE VIEW `{project_id}.{dataset_id}.v_segment_distribution` AS
SELECT
  Segment,
  COUNT(*) AS Count,
  ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2) AS Percentage
FROM
  `{project_id}.{dataset_id}.customer_segments`
GROUP BY
  Segment
ORDER BY
  Count DESC;

-- 3. RFM Score Distribution
CREATE OR REPLACE VIEW `{project_id}.{dataset_id}.v_rfm_score_distribution` AS
SELECT
  R_Score,
  F_Score,
  M_Score,
  COUNT(*) AS CustomerCount
FROM
  `{project_id}.{dataset_id}.rfm_features`
GROUP BY
  R_Score,
  F_Score,
  M_Score
ORDER BY
  R_Score DESC,
  F_Score DESC,
  M_Score DESC;

-- 4. Top Customers by Segment
CREATE OR REPLACE VIEW `{project_id}.{dataset_id}.v_top_customers` AS
SELECT
  cs.CustomerID,
  cs.Segment,
  cs.Recency,
  cs.Frequency,
  cs.Monetary,
  rf.RFM_Score
FROM
  `{project_id}.{dataset_id}.customer_segments` cs
JOIN
  `{project_id}.{dataset_id}.rfm_features` rf
ON
  cs.CustomerID = rf.CustomerID
ORDER BY
  cs.Monetary DESC
LIMIT 100;

-- 5. Monthly Customer Trends
CREATE OR REPLACE VIEW `{project_id}.{dataset_id}.v_monthly_trends` AS
SELECT
  DATE_TRUNC(DATE(PARSE_DATETIME('%m/%d/%Y %H:%M', InvoiceDate)), MONTH) AS Month,
  COUNT(DISTINCT CustomerID) AS UniqueCustomers,
  COUNT(DISTINCT InvoiceNo) AS TotalOrders,
  SUM(Quantity * UnitPrice) AS TotalRevenue
FROM
  `{project_id}.{dataset_id}.orders_raw`
WHERE
  CustomerID IS NOT NULL
  AND CustomerID != ''
GROUP BY
  Month
ORDER BY
  Month DESC;

-- 6. Segment Performance Metrics
CREATE OR REPLACE VIEW `{project_id}.{dataset_id}.v_segment_performance` AS
SELECT
  cs.Segment,
  COUNT(DISTINCT cs.CustomerID) AS CustomerCount,
  AVG(cs.Recency) AS AvgRecency,
  AVG(cs.Frequency) AS AvgFrequency,
  AVG(cs.Monetary) AS AvgMonetary,
  SUM(cs.Monetary) AS TotalRevenue,
  AVG(cs.Monetary) / AVG(cs.Frequency) AS AvgOrderValue
FROM
  `{project_id}.{dataset_id}.customer_segments` cs
GROUP BY
  cs.Segment
ORDER BY
  TotalRevenue DESC;


