from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
from google.cloud import bigquery
import pandas as pd

default_args = {
    'owner': 'krutarth',
    'depends_on_past': False,
    'email_on_failure': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

def extract_campaign_data(**context):
    client = bigquery.Client()
    query = '''
        SELECT
            date,
            trafficSource.source AS source,
            trafficSource.medium AS medium,
            trafficSource.campaign AS campaign,
            COUNT(*) AS sessions,
            SUM(totals.bounces) AS bounces,
            SUM(totals.transactions) AS transactions,
            ROUND(SUM(totals.transactionRevenue)/1000000, 2) AS revenue,
            SUM(totals.pageviews) AS pageviews,
            SUM(totals.timeOnSite) AS time_on_site
        FROM `bigquery-public-data.google_analytics_sample.ga_sessions_*`
        WHERE _TABLE_SUFFIX BETWEEN '20160801' AND '20170801'
        GROUP BY 1, 2, 3, 4
        ORDER BY date, sessions DESC
    '''
    df = client.query(query).to_dataframe()
    output_path = '/opt/airflow/data/raw_campaign_data.csv'
    df.to_csv(output_path, index=False)
    print(f'Extracted {len(df)} rows to {output_path}')
    return len(df)

def validate_data(**context):
    df = pd.read_csv('/opt/airflow/data/raw_campaign_data.csv')
    print(f'Total rows: {len(df)}')
    print(f'Date range: {df.date.min()} to {df.date.max()}')
    print(f'Null counts:\n{df.isnull().sum()}')
    print(f'Unique campaigns: {df.campaign.nunique()}')
    print(f'Unique mediums: {df.medium.unique()}')
    assert len(df) > 0, 'No data extracted!'
    print('Validation passed!')

with DAG(
    'extract_campaign_data',
    default_args=default_args,
    description='Extract Google Analytics campaign data from BigQuery',
    schedule='@daily',
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=['marketing', 'bigquery'],
) as dag:

    extract_task = PythonOperator(
        task_id='extract_campaign_data',
        python_callable=extract_campaign_data,
    )

    validate_task = PythonOperator(
        task_id='validate_data',
        python_callable=validate_data,
    )

    extract_task >> validate_task