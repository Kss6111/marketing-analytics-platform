# Marketing Analytics Platform — Key Findings
## A/B Test: CPC (Paid) vs Organic Traffic
**Dataset:** Google Analytics Sample — Google Merchandise Store (Aug 2016 – Aug 2017)  
**Pipeline:** BigQuery → Airflow → PySpark → Statistical Analysis

---

## Finding 1: CPC Traffic Converts 2x Better Than Organic (Statistically Significant)

**Result:** CPC conversion rate (1.90%) is double the organic rate (0.95%)  
**Statistical Test:** Two-proportion z-test  
**Z-statistic:** -10.62 | **P-value:** < 0.000001  
**95% CI — Organic:** (0.91%, 0.99%)  
**95% CI — CPC:** (1.66%, 2.13%)  
**Conclusion:** The confidence intervals do not overlap, and p < 0.05.
We reject the null hypothesis. CPC traffic converts significantly better than organic.

**Business Recommendation:** Increase CPC budget allocation — paid traffic
delivers measurably higher conversion rates backed by statistical evidence.

---

## Finding 2: CPC Generates 168% More Revenue Per Session (Statistically Significant)

**Result:** CPC averages $1.72 per session vs Organic $0.64 per session  
**Statistical Test:** Welch's t-test (does not assume equal variances)  
**T-statistic:** -2.30 | **P-value:** 0.0217  
**Effect Size (Cohen's d):** 0.1225 (small effect)  
**Conclusion:** Statistically significant (p < 0.05) but small effect size.
The difference is real but modest in magnitude — driven partly by a few
high-value CPC sessions.

**Business Recommendation:** CPC campaigns are generating strong revenue ROI.
However, the small effect size suggests optimizing CPC landing pages could
further increase revenue per session.

---

## Finding 3: CPC Traffic Is More Engaged — Lower Bounce Rate (Statistically Significant)

**Result:** CPC bounce rate (41.15%) is 9.74 percentage points lower than organic (50.89%)  
**Statistical Test:** Mann-Whitney U test (non-parametric — used because bounce
rate distribution is skewed)  
**U-statistic:** 612,076.5 | **P-value:** < 0.000001  
**Conclusion:** CPC visitors are significantly more engaged — they view more
pages and are less likely to immediately leave.

**Business Recommendation:** CPC traffic quality is higher than organic.
The combination of better conversion, higher revenue, and lower bounce rate
suggests CPC campaigns are well-targeted to high-intent buyers.

---

## Statistical Power Note

**Power:** 74.5% (below the 80% threshold)  
**Interpretation:** The test is slightly underpowered due to the smaller CPC
sample size (658 records, 13,079 sessions) vs organic (1,507 records, 234,381
sessions). However, the extreme p-values on Tests 1 and 3 (p ≈ 0) provide
strong confidence in those findings regardless of power.

---

## Summary Table

| Metric | Organic (Control) | CPC (Treatment) | P-value | Significant |
|--------|-------------------|-----------------|---------|-------------|
| Conversion Rate | 0.95% | 1.90% | <0.000001 | ✅ YES |
| Revenue/Session | $0.64 | $1.72 | 0.0217 | ✅ YES |
| Bounce Rate | 50.89% | 41.15% | <0.000001 | ✅ YES |

---

## Interview One-Liner
*"I ran a statistically rigorous A/B test on real Google Analytics data comparing
CPC vs organic traffic. Using z-tests, Welch's t-tests, and Mann-Whitney U tests,
I found CPC converts 2x better (p < 0.000001) and generates 168% more revenue
per session (p = 0.02), with a small but statistically significant effect size."*