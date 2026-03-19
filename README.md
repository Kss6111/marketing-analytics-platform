# Marketing Analytics Platform with A/B Testing

An end-to-end marketing analytics pipeline built on real Google Analytics data from the Google Merchandise Store (August 2016 – August 2017). The platform ingests raw session data, processes it at scale, runs statistically rigorous A/B tests, and delivers insights through an interactive dashboard.

---

## Architecture

```
BigQuery Public Data → Airflow (Docker) → PySpark → BigQuery → Python → Tableau
```

---

## Tech Stack

| Tool | Purpose |
|---|---|
| Apache Airflow (Docker) | Pipeline orchestration and scheduling |
| PySpark 4.1.1 | Large-scale data processing and transformation |
| Google BigQuery | Cloud data warehouse |
| Python (scipy, statsmodels, pandas) | Statistical analysis and A/B testing |
| Tableau Public | Interactive dashboard and data visualization |

---

## Dataset

**Source:** Google Analytics Sample — BigQuery Public Data  
**Store:** Google Merchandise Store  
**Period:** August 2016 – August 2017 (366 days)  
**Volume:** 12,221 daily campaign-level aggregated records across all traffic sources  

---

## Project Structure

```
marketing_analytics/
├── dags/
│   └── extract_campaign_data.py        # Airflow DAG — extracts campaign data from BigQuery
├── notebooks/
│   ├── spark_processing.py             # PySpark cleaning, transformation, A/B group assignment
│   ├── load_to_bigquery.py             # Loads processed datasets into BigQuery
│   ├── ab_testing_analysis.py          # Statistical A/B testing and visualizations
│   └── findings.md                     # Detailed findings and statistical results
├── sql/
│   └── exploration_queries.sql         # BigQuery exploration and analysis queries
├── visuals/
│   └── ab_test_results.png             # A/B test result visualizations
└── docker-compose.yml                  # Airflow local environment setup
```

---

## Pipeline

1. **Extract** — Airflow DAG queries the BigQuery public Google Analytics dataset and extracts campaign-level session data for the full year
2. **Transform** — PySpark cleans nulls, parses dates, computes derived metrics (conversion rate, bounce rate, revenue per session), and assigns A/B test groups
3. **Load** — Processed datasets are loaded into a dedicated BigQuery dataset (`marketing_analytics`) with four tables
4. **Analyze** — Python statistical tests compare CPC vs organic traffic across conversion rate, revenue per session, and bounce rate
5. **Visualize** — Tableau dashboard communicates findings across four interactive charts

---

## A/B Test Design

**Business Question:** Does paid CPC traffic drive meaningfully better outcomes than organic traffic?

**Groups:**
- **Control (A):** Organic traffic — 1,507 records, 234,381 sessions
- **Treatment (B):** CPC (paid search) traffic — 658 records, 13,079 sessions

**Metrics Tested:**
- Conversion rate (transactions / sessions)
- Revenue per session
- Bounce rate

---

## Results

| Metric | Organic (Control) | CPC (Treatment) | Relative Lift | P-value | Significant |
|---|---|---|---|---|---|
| Conversion Rate | 0.95% | 1.90% | +100% | < 0.000001 | Yes |
| Revenue / Session | $0.64 | $1.72 | +168% | 0.0217 | Yes |
| Bounce Rate | 50.89% | 41.15% | -9.74pp | < 0.000001 | Yes |

**Statistical Methods:**
- Conversion Rate: Two-proportion z-test (z = -10.62)
- Revenue per Session: Welch's t-test (t = -2.30) + Cohen's d effect size (d = 0.12, small)
- Bounce Rate: Mann-Whitney U test (U = 612,076.5) — non-parametric, used due to skewed distribution
- Statistical Power: 74.5% — slightly below the 80% threshold due to smaller CPC sample size; extreme p-values on Tests 1 and 3 provide strong confidence regardless

**Confidence Intervals (95%):**
- Organic conversion rate: (0.91%, 0.99%)
- CPC conversion rate: (1.66%, 2.13%)
- Intervals do not overlap — result is robust

---

## Key Findings

**Finding 1: CPC traffic converts at 2x the rate of organic traffic**  
CPC sessions convert at 1.90% compared to 0.95% for organic — a statistically significant 100% relative lift (p < 0.000001). The non-overlapping confidence intervals confirm this is not a result of random variation. Paid search campaigns are delivering visitors with significantly higher purchase intent.

**Finding 2: CPC generates 168% more revenue per session**  
Average revenue per CPC session is $1.72 versus $0.64 for organic (p = 0.02). While the effect size is small (Cohen's d = 0.12), the difference is statistically significant and practically meaningful at scale. Across 13,079 CPC sessions, this represents approximately $14,200 in incremental revenue compared to what the same volume of organic traffic would have generated.

**Finding 3: CPC visitors are more engaged — lower bounce rate by 9.74 percentage points**  
CPC traffic bounces at 41.15% versus 50.89% for organic (p < 0.000001). Lower bounce rates indicate that paid search visitors are landing on more relevant pages, spending more time on site, and engaging more deeply with content — consistent with higher conversion rates.

---

## Business Recommendations

1. **Increase CPC budget allocation** — All three metrics favor CPC traffic across a full year of data. The revenue-per-session advantage ($1.72 vs $0.64) justifies higher cost-per-click bids, provided CPA remains below the average order value.

2. **Optimize organic landing pages** — The 50.89% bounce rate for organic traffic is high. Improving landing page relevance and content quality for organic visitors could close the conversion gap without additional media spend.

3. **Prioritize CPC spend on high-converting days** — Day-of-week analysis shows Saturday (1.48% conversion), Monday (1.30%), and Friday ($3.79 avg revenue/session) outperform Thursday (0.68%) and Sunday (0.86%). Shifting CPC budget toward these days could improve overall campaign efficiency.

4. **Investigate CPM channel performance** — Display (CPM/DFA) shows the highest average conversion rate (2.6%) in the channel performance analysis, despite a smaller session volume. This warrants further budget experimentation.

---

## Dashboard

![Marketing Analytics Dashboard](visuals/dashboard_overview.png)

[View Live Tableau Dashboard](https://public.tableau.com/views/marketing_analytics_dashboard/MarketingAnalyticsDashboard)

---

## Setup & Reproduction

### Prerequisites
- Docker Desktop
- Python 3.11
- Google Cloud account with BigQuery API enabled
- Java 17 (required for PySpark)

### Steps

**1. Clone the repository**
```bash
git clone https://github.com/Kss6111/marketing-analytics-platform.git
cd marketing-analytics-platform
```

**2. Set up Python environment**
```bash
py -3.11 -m venv venv
venv\Scripts\Activate.ps1
pip install pyspark pandas scipy statsmodels matplotlib seaborn google-cloud-bigquery google-cloud-bigquery-storage pyarrow db-dtypes pandas-gbq
```

**3. Configure GCP credentials**
```bash
# Place your service account key in the project root
# Set environment variable
setx GOOGLE_APPLICATION_CREDENTIALS "C:\path\to\gcp_credentials.json"
```

**4. Start Airflow**
```bash
docker compose up airflow-init
docker compose up -d
# Access UI at http://localhost:8080 (admin / admin)
```

**5. Run the pipeline**
```bash
# Trigger the DAG in Airflow UI, then:
python notebooks/spark_processing.py
python notebooks/load_to_bigquery.py
python notebooks/ab_testing_analysis.py
```