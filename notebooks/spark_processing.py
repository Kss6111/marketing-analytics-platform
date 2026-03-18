from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import *
import os

# Suppress verbose logs
os.environ['PYSPARK_PYTHON'] = 'python'

# Initialize SparkSession
spark = SparkSession.builder \
    .appName('MarketingAnalytics') \
    .master('local[*]') \
    .config('spark.driver.memory', '4g') \
    .config('spark.sql.legacy.timeParserPolicy', 'LEGACY') \
    .config('spark.driver.extraJavaOptions', '-Djava.security.manager=allow') \
    .config('spark.executor.extraJavaOptions', '-Djava.security.manager=allow') \
    .getOrCreate()

spark.sparkContext.setLogLevel('WARN')
print('✅ SparkSession created successfully!')
print(f'Spark version: {spark.version}')

# ── LOAD RAW DATA ─────────────────────────────────────
df = spark.read.csv(
    'data/raw_campaign_data.csv',
    header=True,
    inferSchema=True
)

print(f'\n✅ Raw data loaded: {df.count()} rows')
print('Schema:')
df.printSchema()

# ── CLEANING ──────────────────────────────────────────
# Fill nulls
df = df.fillna({
    'campaign': '(not set)',
    'source': '(direct)',
    'medium': '(none)',
    'bounces': 0,
    'transactions': 0,
    'revenue': 0.0,
    'pageviews': 0,
    'time_on_site': 0
})

# Parse date column (format is yyyyMMdd integer)
df = df.withColumn('date',
    F.to_date(F.col('date').cast('string'), 'yyyyMMdd'))

# Add derived columns
df = df \
    .withColumn('bounce_rate',
        F.when(F.col('sessions') > 0,
            F.round(F.col('bounces') / F.col('sessions') * 100, 2)
        ).otherwise(0)
    ) \
    .withColumn('conversion_rate',
        F.when(F.col('sessions') > 0,
            F.round(F.col('transactions') / F.col('sessions') * 100, 2)
        ).otherwise(0)
    ) \
    .withColumn('revenue_per_session',
        F.when(F.col('sessions') > 0,
            F.round(F.col('revenue') / F.col('sessions'), 2)
        ).otherwise(0)
    ) \
    .withColumn('avg_time_on_site',
        F.when(F.col('sessions') > 0,
            F.round(F.col('time_on_site') / F.col('sessions'), 0)
        ).otherwise(0)
    ) \
    .withColumn('month', F.month('date')) \
    .withColumn('day_of_week', F.dayofweek('date')) \
    .withColumn('week_of_year', F.weekofyear('date'))

print('\n✅ Cleaning and derived columns done!')

# ── A/B TEST ASSIGNMENT ───────────────────────────────
# Control group A = organic traffic
# Treatment group B = paid CPC traffic
df = df.withColumn('ab_group',
    F.when(F.col('medium') == 'organic', 'A_control')
    .when(F.col('medium') == 'cpc', 'B_treatment')
    .otherwise('excluded')
)

ab_df = df.filter(F.col('ab_group').isin(['A_control', 'B_treatment']))

print(f'\n✅ A/B test groups assigned:')
ab_df.groupBy('ab_group').agg(
    F.count('*').alias('records'),
    F.sum('sessions').alias('total_sessions'),
    F.round(F.avg('conversion_rate'), 4).alias('avg_conversion_rate'),
    F.round(F.avg('revenue_per_session'), 2).alias('avg_revenue_per_session')
).show()

# ── AGGREGATIONS ──────────────────────────────────────
# Monthly summary
monthly_df = df.groupBy('month', 'medium').agg(
    F.sum('sessions').alias('total_sessions'),
    F.sum('transactions').alias('total_transactions'),
    F.round(F.sum('revenue'), 2).alias('total_revenue'),
    F.round(F.avg('conversion_rate'), 4).alias('avg_conversion_rate'),
    F.round(F.avg('bounce_rate'), 2).alias('avg_bounce_rate')
).orderBy('month', 'total_sessions')

# Campaign performance
campaign_df = df.groupBy('campaign', 'medium', 'source').agg(
    F.sum('sessions').alias('total_sessions'),
    F.sum('transactions').alias('total_transactions'),
    F.round(F.sum('revenue'), 2).alias('total_revenue'),
    F.round(F.avg('conversion_rate'), 4).alias('avg_conversion_rate'),
    F.round(F.avg('bounce_rate'), 2).alias('avg_bounce_rate'),
    F.round(F.avg('revenue_per_session'), 2).alias('avg_revenue_per_session')
).orderBy(F.desc('total_revenue'))

# ── SAVE OUTPUTS ──────────────────────────────────────
df.toPandas().to_csv('data/processed_campaign_data.csv', index=False)
ab_df.toPandas().to_csv('data/ab_test_data.csv', index=False)
monthly_df.toPandas().to_csv('data/monthly_summary.csv', index=False)
campaign_df.toPandas().to_csv('data/campaign_performance.csv', index=False)

print(f'\n✅ All outputs saved!')
print(f'Processed rows: {df.count()}')
print(f'A/B test rows: {ab_df.count()}')
print(f'\nMonthly summary preview:')
monthly_df.show(5)
print(f'\nTop campaigns by revenue:')
campaign_df.show(5)

spark.stop()
print('\n✅ Spark processing complete!')