-- SQL query to create RFM features from orders_raw table
-- Creates rfm_features table with Recency, Frequency, and Monetary values

CREATE OR REPLACE TABLE `{project_id}.{dataset_id}.rfm_features` AS
WITH order_summary AS (
  SELECT
    CustomerID,
    InvoiceNo,
    -- Parse InvoiceDate (assuming format: MM/DD/YYYY HH:MM)
    PARSE_DATETIME('%m/%d/%Y %H:%M', InvoiceDate) AS InvoiceDateTime,
    SUM(Quantity * UnitPrice) AS OrderValue,
    COUNT(DISTINCT InvoiceNo) AS OrderCount
  FROM
    `{project_id}.{dataset_id}.orders_raw`
  WHERE
    CustomerID IS NOT NULL
    AND CustomerID != ''
    AND Quantity > 0
    AND UnitPrice > 0
  GROUP BY
    CustomerID,
    InvoiceNo,
    InvoiceDate
),
customer_metrics AS (
  SELECT
    CustomerID,
    MAX(InvoiceDateTime) AS LastPurchaseDate,
    COUNT(DISTINCT InvoiceNo) AS Frequency,
    SUM(OrderValue) AS Monetary,
    DATE_DIFF(CURRENT_DATE(), DATE(MAX(InvoiceDateTime)), DAY) AS Recency
  FROM
    order_summary
  GROUP BY
    CustomerID
)
SELECT
  CustomerID,
  Recency,
  Frequency,
  Monetary,
  LastPurchaseDate,
  -- RFM Scores (1-5 scale, where 5 is best)
  CASE
    WHEN Recency <= 30 THEN 5
    WHEN Recency <= 60 THEN 4
    WHEN Recency <= 90 THEN 3
    WHEN Recency <= 180 THEN 2
    ELSE 1
  END AS R_Score,
  CASE
    WHEN Frequency >= 50 THEN 5
    WHEN Frequency >= 30 THEN 4
    WHEN Frequency >= 15 THEN 3
    WHEN Frequency >= 5 THEN 2
    ELSE 1
  END AS F_Score,
  CASE
    WHEN Monetary >= 5000 THEN 5
    WHEN Monetary >= 2000 THEN 4
    WHEN Monetary >= 1000 THEN 3
    WHEN Monetary >= 500 THEN 2
    ELSE 1
  END AS M_Score,
  -- Combined RFM Score
  CONCAT(
    CAST(CASE
      WHEN Recency <= 30 THEN 5
      WHEN Recency <= 60 THEN 4
      WHEN Recency <= 90 THEN 3
      WHEN Recency <= 180 THEN 2
      ELSE 1
    END AS STRING),
    CAST(CASE
      WHEN Frequency >= 50 THEN 5
      WHEN Frequency >= 30 THEN 4
      WHEN Frequency >= 15 THEN 3
      WHEN Frequency >= 5 THEN 2
      ELSE 1
    END AS STRING),
    CAST(CASE
      WHEN Monetary >= 5000 THEN 5
      WHEN Monetary >= 2000 THEN 4
      WHEN Monetary >= 1000 THEN 3
      WHEN Monetary >= 500 THEN 2
      ELSE 1
    END AS STRING)
  ) AS RFM_Score
FROM
  customer_metrics;

