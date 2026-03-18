import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.stats import chi2_contingency, ttest_ind, mannwhitneyu
import statsmodels.stats.proportion as proportion
from statsmodels.stats.power import TTestIndPower
import warnings
warnings.filterwarnings('ignore')

# ── LOAD DATA ─────────────────────────────────────────
df = pd.read_csv('data/ab_test_data.csv')

print('=' * 60)
print('A/B TEST ANALYSIS: Organic (Control) vs CPC (Treatment)')
print('=' * 60)
print(f'\nTotal records: {len(df)}')
print(f'Group counts:\n{df["ab_group"].value_counts()}')

# Split into control and treatment
control = df[df['ab_group'] == 'A_control']
treatment = df[df['ab_group'] == 'B_treatment']

print(f'\nControl (Organic): {len(control)} records, {control["sessions"].sum()} sessions')
print(f'Treatment (CPC):   {len(treatment)} records, {treatment["sessions"].sum()} sessions')

# ── TEST 1: CONVERSION RATE ───────────────────────────
print('\n' + '=' * 60)
print('TEST 1: Conversion Rate — Organic vs CPC')
print('=' * 60)

ctrl_conversions = int(control['transactions'].sum())
ctrl_sessions = int(control['sessions'].sum())
trt_conversions = int(treatment['transactions'].sum())
trt_sessions = int(treatment['sessions'].sum())

ctrl_rate = ctrl_conversions / ctrl_sessions
trt_rate = trt_conversions / trt_sessions

print(f'Control  conversion rate: {ctrl_rate:.4f} ({ctrl_rate*100:.2f}%)')
print(f'Treatment conversion rate: {trt_rate:.4f} ({trt_rate*100:.2f}%)')
print(f'Relative lift: {((trt_rate - ctrl_rate) / ctrl_rate * 100):.2f}%')

# Two-proportion z-test
count = np.array([ctrl_conversions, trt_conversions])
nobs = np.array([ctrl_sessions, trt_sessions])
stat, pvalue = proportion.proportions_ztest(count, nobs)

print(f'\nZ-statistic: {stat:.4f}')
print(f'P-value: {pvalue:.6f}')
print(f'Statistically significant (p < 0.05): {pvalue < 0.05}')

# Confidence intervals
ci_ctrl = proportion.proportion_confint(ctrl_conversions, ctrl_sessions, alpha=0.05)
ci_trt = proportion.proportion_confint(trt_conversions, trt_sessions, alpha=0.05)
print(f'\nControl  95% CI: ({ci_ctrl[0]*100:.2f}%, {ci_ctrl[1]*100:.2f}%)')
print(f'Treatment 95% CI: ({ci_trt[0]*100:.2f}%, {ci_trt[1]*100:.2f}%)')

# ── TEST 2: REVENUE PER SESSION ───────────────────────
print('\n' + '=' * 60)
print('TEST 2: Revenue Per Session — Organic vs CPC')
print('=' * 60)

ctrl_rps = control['revenue_per_session']
trt_rps = treatment['revenue_per_session']

print(f'Control  avg revenue/session: ${ctrl_rps.mean():.4f}')
print(f'Treatment avg revenue/session: ${trt_rps.mean():.4f}')
print(f'Relative lift: {((trt_rps.mean() - ctrl_rps.mean()) / ctrl_rps.mean() * 100):.2f}%')

# Welch's t-test
t_stat, p_val = ttest_ind(ctrl_rps, trt_rps, equal_var=False)
print(f'\nT-statistic: {t_stat:.4f}')
print(f'P-value: {p_val:.6f}')
print(f'Statistically significant (p < 0.05): {p_val < 0.05}')

# Cohen's d effect size
pooled_std = np.sqrt((ctrl_rps.std()**2 + trt_rps.std()**2) / 2)
cohens_d = (trt_rps.mean() - ctrl_rps.mean()) / pooled_std
magnitude = "small" if abs(cohens_d) < 0.2 else "medium" if abs(cohens_d) < 0.5 else "large"
print(f'\nEffect size (Cohen\'s d): {cohens_d:.4f}')
print(f'Effect magnitude: {magnitude}')

# ── TEST 3: BOUNCE RATE ───────────────────────────────
print('\n' + '=' * 60)
print('TEST 3: Bounce Rate — Organic vs CPC')
print('=' * 60)

ctrl_bounce = control['bounce_rate']
trt_bounce = treatment['bounce_rate']

print(f'Control  avg bounce rate: {ctrl_bounce.mean():.2f}%')
print(f'Treatment avg bounce rate: {trt_bounce.mean():.2f}%')
print(f'Difference: {(trt_bounce.mean() - ctrl_bounce.mean()):.2f}%')

# Mann-Whitney U test
u_stat, p_val_bounce = mannwhitneyu(ctrl_bounce, trt_bounce, alternative='two-sided')
print(f'\nMann-Whitney U statistic: {u_stat:.4f}')
print(f'P-value: {p_val_bounce:.6f}')
print(f'Statistically significant (p < 0.05): {p_val_bounce < 0.05}')

# ── STATISTICAL POWER ANALYSIS ────────────────────────
print('\n' + '=' * 60)
print('STATISTICAL POWER ANALYSIS')
print('=' * 60)

analysis = TTestIndPower()
effect_size = abs(cohens_d)
power = analysis.power(
    effect_size=effect_size,
    nobs1=len(ctrl_rps),
    ratio=len(trt_rps)/len(ctrl_rps),
    alpha=0.05
)
print(f'Effect size used: {effect_size:.4f}')
print(f'Control sample size: {len(ctrl_rps)}')
print(f'Treatment sample size: {len(trt_rps)}')
print(f'Statistical power: {power:.4f} ({power*100:.1f}%)')
interpretation = "✅ Sufficient power (>80%)" if power > 0.8 else "⚠️ Insufficient power (<80%) — results should be interpreted cautiously"
print(f'Interpretation: {interpretation}')

# ── SUMMARY TABLE ─────────────────────────────────────
print('\n' + '=' * 60)
print('SUMMARY: A/B TEST RESULTS')
print('=' * 60)
print(f'{"Metric":<25} {"Control":>12} {"Treatment":>12} {"P-value":>10} {"Significant":>12}')
print('-' * 75)
print(f'{"Conversion Rate":<25} {ctrl_rate*100:>11.2f}% {trt_rate*100:>11.2f}% {pvalue:>10.6f} {"✅ YES" if pvalue < 0.05 else "❌ NO":>12}')
print(f'{"Revenue/Session":<25} ${ctrl_rps.mean():>11.4f} ${trt_rps.mean():>11.4f} {p_val:>10.6f} {"✅ YES" if p_val < 0.05 else "❌ NO":>12}')
print(f'{"Bounce Rate":<25} {ctrl_bounce.mean():>11.2f}% {trt_bounce.mean():>11.2f}% {p_val_bounce:>10.6f} {"✅ YES" if p_val_bounce < 0.05 else "❌ NO":>12}')

# ── VISUALIZATIONS ────────────────────────────────────
print('\nGenerating visualizations...')
fig, axes = plt.subplots(1, 3, figsize=(15, 5))
fig.suptitle('A/B Test Results: Organic (Control) vs CPC (Treatment)', fontsize=14, fontweight='bold')

# Plot 1: Conversion rates
rates = [ctrl_rate*100, trt_rate*100]
colors = ['steelblue', 'tomato']
bars = axes[0].bar(['Organic\n(Control)', 'CPC\n(Treatment)'], rates, color=colors, width=0.5)
axes[0].set_title('Conversion Rate by Group', fontweight='bold')
axes[0].set_ylabel('Conversion Rate (%)')
for i, v in enumerate(rates):
    axes[0].text(i, v + 0.01, f'{v:.2f}%', ha='center', fontweight='bold')

# Plot 2: Revenue per session distribution
axes[1].hist(ctrl_rps, alpha=0.6, label='Organic (Control)', color='steelblue', bins=30)
axes[1].hist(trt_rps, alpha=0.6, label='CPC (Treatment)', color='tomato', bins=30)
axes[1].set_title('Revenue Per Session Distribution', fontweight='bold')
axes[1].set_xlabel('Revenue Per Session ($)')
axes[1].set_ylabel('Frequency')
axes[1].legend()

# Plot 3: Bounce rate box plot
axes[2].boxplot([ctrl_bounce, trt_bounce],
    labels=['Organic\n(Control)', 'CPC\n(Treatment)'],
    patch_artist=True,
    boxprops=dict(facecolor='steelblue', alpha=0.6),
)
axes[2].set_title('Bounce Rate Distribution', fontweight='bold')
axes[2].set_ylabel('Bounce Rate (%)')

plt.tight_layout()
plt.savefig('visuals/ab_test_results.png', dpi=150, bbox_inches='tight')
plt.show()
print('✅ Visualization saved to visuals/ab_test_results.png')
print('\n✅ A/B test analysis complete!')