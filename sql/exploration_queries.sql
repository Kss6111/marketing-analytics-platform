-- ============================================
-- Project 3: Marketing Analytics Platform
-- BigQuery Data Exploration Queries
-- Dataset: bigquery-public-data.google_analytics_sample
-- ============================================

-- Query 1: List all available tables in the dataset
SELECT table_name
FROM `bigquery-public-data.google_analytics_sample.INFORMATION_SCHEMA.TABLES`
ORDER BY table_name;

-- Query 2: Preview raw session data structure
SELECT *
FROM `bigquery-public-data.google_analytics_sample.ga_sessions_20170801`
LIMIT 5;

-- Query 3: Sessions by traffic source and campaign (single day)
SELECT
  trafficSource.source AS traffic_source,
  trafficSource.medium AS traffic_medium,
  trafficSource.campaign AS campaign_name,
  COUNT(*) AS sessions,
  SUM(totals.transactions) AS total_transactions,
  ROUND(SUM(totals.transactionRevenue)/1000000, 2) AS total_revenue
FROM `bigquery-public-data.google_analytics_sample.ga_sessions_20170801`
GROUP BY 1, 2, 3
ORDER BY sessions DESC
LIMIT 20;

-- Query 4: Check full date range available
SELECT
  MIN(_TABLE_SUFFIX) AS earliest_date,
  MAX(_TABLE_SUFFIX) AS latest_date,
  COUNT(DISTINCT _TABLE_SUFFIX) AS days_available
FROM `bigquery-public-data.google_analytics_sample.ga_sessions_*`;

-- ============================================
-- Verification Queries (Your Own Dataset)
-- Run these after load_to_bigquery.py
-- ============================================

-- Query 5: A/B test group summary from your own dataset
SELECT
  ab_group,
  COUNT(*) AS records,
  SUM(sessions) AS total_sessions,
  ROUND(SUM(transactions) / SUM(sessions) * 100, 4) AS conversion_rate_pct,
  ROUND(AVG(revenue_per_session), 4) AS avg_revenue_per_session
FROM `marketing-analytics-490616.marketing_analytics.ab_test_data`
GROUP BY ab_group
ORDER BY conversion_rate_pct DESC;

-- Query 6: Top 10 campaigns by revenue
SELECT
  campaign,
  medium,
  source,
  total_sessions,
  total_transactions,
  total_revenue,
  avg_conversion_rate,
  avg_bounce_rate
FROM `marketing-analytics-490616.marketing_analytics.campaign_performance`
ORDER BY total_revenue DESC
LIMIT 10;

-- Query 7: Monthly conversion rate trend by channel
SELECT
  month,
  medium,
  total_sessions,
  total_transactions,
  avg_conversion_rate,
  total_revenue
FROM `marketing-analytics-490616.marketing_analytics.monthly_summary`
ORDER BY month, total_sessions DESC;

-- Query 8: Monthly conversion rate trend by channel
SELECT
  month,
  medium,
  SUM(total_sessions) AS sessions,
  SUM(total_transactions) AS transactions,
  ROUND(SUM(total_transactions) / SUM(total_sessions) * 100, 4) AS conversion_rate,
  ROUND(SUM(total_revenue), 2) AS revenue
FROM `marketing-analytics-490616.marketing_analytics.monthly_summary`
GROUP BY 1, 2
ORDER BY 1, conversion_rate DESC;

-- Query 9: Top 10 campaigns by revenue
SELECT
  campaign,
  medium,
  source,
  total_sessions,
  total_transactions,
  total_revenue,
  avg_conversion_rate,
  avg_bounce_rate,
  ROUND(total_revenue / NULLIF(total_sessions, 0), 2) AS revenue_per_session
FROM `marketing-analytics-490616.marketing_analytics.campaign_performance`
ORDER BY total_revenue DESC
LIMIT 10;

-- Query 10: Day of week performance
SELECT
  day_of_week,
  CASE day_of_week
    WHEN 1 THEN 'Sunday'
    WHEN 2 THEN 'Monday'
    WHEN 3 THEN 'Tuesday'
    WHEN 4 THEN 'Wednesday'
    WHEN 5 THEN 'Thursday'
    WHEN 6 THEN 'Friday'
    WHEN 7 THEN 'Saturday'
  END AS day_name,
  SUM(sessions) AS total_sessions,
  ROUND(AVG(conversion_rate), 4) AS avg_conversion_rate,
  ROUND(AVG(revenue_per_session), 2) AS avg_revenue_per_session
FROM `marketing-analytics-490616.marketing_analytics.processed_campaign_data`
GROUP BY 1, 2
ORDER BY avg_conversion_rate DESC;