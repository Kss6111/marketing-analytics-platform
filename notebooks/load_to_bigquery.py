from google.cloud import bigquery
import pandas as pd
import os
client = bigquery.Client()

project_id = 'marketing-analytics-490616'
dataset_id = 'marketing_analytics'

# Create dataset if it doesn't exist
dataset_ref = f'{project_id}.{dataset_id}'
try:
    client.get_dataset(dataset_ref)
    print(f'✅ Dataset {dataset_id} already exists')
except:
    dataset = bigquery.Dataset(dataset_ref)
    dataset.location = 'US'
    client.create_dataset(dataset)
    print(f'✅ Created dataset {dataset_id}')

# Load each processed file to BigQuery
files = {
    'processed_campaign_data': 'data/processed_campaign_data.csv',
    'ab_test_data': 'data/ab_test_data.csv',
    'monthly_summary': 'data/monthly_summary.csv',
    'campaign_performance': 'data/campaign_performance.csv',
}

for table_name, filepath in files.items():
    df = pd.read_csv(filepath)
    table_ref = f'{dataset_ref}.{table_name}'
    job_config = bigquery.LoadJobConfig(
        write_disposition='WRITE_TRUNCATE',
        autodetect=True,
    )
    job = client.load_table_from_dataframe(df, table_ref, job_config=job_config)
    job.result()
    print(f'✅ Loaded {len(df)} rows into {table_ref}')

print('\n🎉 All tables loaded to BigQuery successfully!')