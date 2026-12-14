"""
3. FEATURE EXPLORATION
=======================

This script explores the impact of the different features on medical charges.

Objectives:
- Analyze the impact of each variable on charges
- Identify correlations
- Test interactions between variables
- Run statistical tests

Author: Data Analysis Team
Date: October 2025
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import os

# Configuration
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

# Paths
DATA_PATH = '../data/insurance_clean.csv'
OUTPUT_DIR = '../visualizations/features'
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("="*80)
print("FEATURE EXPLORATION AND IMPACT ON CHARGES")
print("="*80)

# ============================================================================
# 1. LOADING THE DATA
# ============================================================================

print("\n1. LOADING THE DATA")
print("-" * 40)

df = pd.read_csv(DATA_PATH)
print(f"✓ Dataset loaded: {df.shape[0]} rows × {df.shape[1]} columns")

# ============================================================================
# 2. CORRELATION MATRIX
# ============================================================================

print("\n2. CORRELATION MATRIX")
print("-" * 40)

# Select the numerical columns for the correlation
corr_cols = ['age', 'bmi', 'children', 'charges', 
             'sex_encoded', 'smoker_encoded', 'region_encoded']

correlation_matrix = df[corr_cols].corr()
print("\nCorrelation matrix:")
print(correlation_matrix.round(3))

# Correlations with charges
print("\nCorrelations with CHARGES (sorted by absolute value):")
charges_corr = correlation_matrix['charges'].drop('charges').sort_values(key=abs, ascending=False)
for feature, corr in charges_corr.items():
    print(f"  {feature:20s}: {corr:7.3f}")

# Correlation matrix visualization
plt.figure(figsize=(12, 10))
mask = np.triu(np.ones_like(correlation_matrix, dtype=bool))
sns.heatmap(correlation_matrix, annot=True, fmt='.3f', cmap='coolwarm',
            center=0, square=True, linewidths=1, cbar_kws={"shrink": 0.8},
            mask=mask, vmin=-1, vmax=1)
plt.title('Correlation Matrix of Variables', fontsize=16, fontweight='bold', pad=20)
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/01_matrice_correlation.png', dpi=300, bbox_inches='tight')
plt.close()
print("\n✓ Saved: 01_matrice_correlation.png")

# ============================================================================
# 3. IMPACT OF AGE ON CHARGES
# ============================================================================

print("\n3. IMPACT OF AGE ON CHARGES")
print("-" * 40)

age_corr = df['age'].corr(df['charges'])
print(f"Age-charges correlation: {age_corr:.3f}")

# Statistics by age category
print("\nAverage charges by age category:")
age_stats = df.groupby('age_category')['charges'].agg(['mean', 'median', 'std', 'count'])
print(age_stats.round(2))

# Visualization
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# Scatter plot with regression
axes[0].scatter(df['age'], df['charges'], alpha=0.5, s=30, color='steelblue')
z = np.polyfit(df['age'], df['charges'], 1)
p = np.poly1d(z)
axes[0].plot(df['age'], p(df['age']), "r--", linewidth=2, 
            label=f'Regression: y={z[0]:.2f}x+{z[1]:.2f}')
axes[0].set_xlabel('Age', fontsize=12, fontweight='bold')
axes[0].set_ylabel('Charges ($)', fontsize=12, fontweight='bold')
axes[0].set_title(f'Age-Charges Relationship (r={age_corr:.3f})', fontsize=14, fontweight='bold')
axes[0].legend()
axes[0].grid(True, alpha=0.3)

# Boxplot by category
df.boxplot(column='charges', by='age_category', ax=axes[1], patch_artist=True)
axes[1].set_xlabel('Age Category', fontsize=12, fontweight='bold')
axes[1].set_ylabel('Charges ($)', fontsize=12, fontweight='bold')
axes[1].set_title('Charges by Age Category', fontsize=14, fontweight='bold')
axes[1].get_figure().suptitle('')  # Remove the automatic title
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/02_impact_age.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 02_impact_age.png")

# ============================================================================
# 4. IMPACT OF BMI ON CHARGES
# ============================================================================

print("\n4. IMPACT OF BMI ON CHARGES")
print("-" * 40)

bmi_corr = df['bmi'].corr(df['charges'])
print(f"BMI-charges correlation: {bmi_corr:.3f}")

# Statistics by BMI category
print("\nAverage charges by BMI category:")
bmi_stats = df.groupby('bmi_category')['charges'].agg(['mean', 'median', 'std', 'count'])
print(bmi_stats.round(2))

# Visualization
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# Scatter plot with regression
axes[0].scatter(df['bmi'], df['charges'], alpha=0.5, s=30, color='coral')
z = np.polyfit(df['bmi'], df['charges'], 1)
p = np.poly1d(z)
axes[0].plot(df['bmi'], p(df['bmi']), "r--", linewidth=2,
            label=f'Regression: y={z[0]:.2f}x+{z[1]:.2f}')
axes[0].set_xlabel('BMI', fontsize=12, fontweight='bold')
axes[0].set_ylabel('Charges ($)', fontsize=12, fontweight='bold')
axes[0].set_title(f'BMI-Charges Relationship (r={bmi_corr:.3f})', fontsize=14, fontweight='bold')
axes[0].legend()
axes[0].grid(True, alpha=0.3)

# Boxplot by category
df.boxplot(column='charges', by='bmi_category', ax=axes[1], patch_artist=True)
axes[1].set_xlabel('BMI Category', fontsize=12, fontweight='bold')
axes[1].set_ylabel('Charges ($)', fontsize=12, fontweight='bold')
axes[1].set_title('Charges by BMI Category', fontsize=14, fontweight='bold')
axes[1].tick_params(axis='x', rotation=45)
axes[1].get_figure().suptitle('')
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/03_impact_bmi.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 03_impact_bmi.png")

# ============================================================================
# 5. IMPACT OF SMOKER STATUS (MAJOR FACTOR)
# ============================================================================

print("\n5. IMPACT OF SMOKER STATUS ON CHARGES")
print("-" * 40)

# Statistics
non_smoker_charges = df[df['smoker'] == 'no']['charges']
smoker_charges = df[df['smoker'] == 'yes']['charges']

print(f"Average charges (non-smoker): ${non_smoker_charges.mean():.2f}")
print(f"Average charges (smoker): ${smoker_charges.mean():.2f}")
print(f"Difference: ${smoker_charges.mean() - non_smoker_charges.mean():.2f}")
print(f"Ratio: {smoker_charges.mean() / non_smoker_charges.mean():.2f}x")

# Statistical test
t_stat, p_value = stats.ttest_ind(non_smoker_charges, smoker_charges)
print(f"\nStudent's t-test:")
print(f"  t-statistic: {t_stat:.4f}")
print(f"  p-value: {p_value:.4e}")
print(f"  Significant (α=0.05): {'YES' if p_value < 0.05 else 'NO'}")

# Visualization
fig, axes = plt.subplots(1, 3, figsize=(18, 5))

# Boxplot
smoker_data = [non_smoker_charges, smoker_charges]
bp = axes[0].boxplot(smoker_data, tick_labels=['Non-smoker', 'Smoker'], patch_artist=True)
bp['boxes'][0].set_facecolor('lightgreen')
bp['boxes'][1].set_facecolor('lightcoral')
axes[0].set_ylabel('Charges ($)', fontsize=12, fontweight='bold')
axes[0].set_title('Charges: Smoker vs Non-smoker', fontsize=14, fontweight='bold')
axes[0].grid(True, alpha=0.3, axis='y')

# Violin plot
sns.violinplot(data=df, x='smoker', y='charges', ax=axes[1], palette=['lightgreen', 'lightcoral'])
axes[1].set_xlabel('Smoker Status', fontsize=12, fontweight='bold')
axes[1].set_ylabel('Charges ($)', fontsize=12, fontweight='bold')
axes[1].set_title('Distribution of Charges by Smoker Status', fontsize=14, fontweight='bold')

# Bar plot of the means
smoker_means = df.groupby('smoker')['charges'].mean()
bars = axes[2].bar(smoker_means.index, smoker_means.values, 
                   color=['lightgreen', 'lightcoral'], alpha=0.7, edgecolor='black')
axes[2].set_xlabel('Smoker Status', fontsize=12, fontweight='bold')
axes[2].set_ylabel('Average Charges ($)', fontsize=12, fontweight='bold')
axes[2].set_title('Average Charges by Smoker Status', fontsize=14, fontweight='bold')
axes[2].grid(True, alpha=0.3, axis='y')

for i, v in enumerate(smoker_means.values):
    axes[2].text(i, v + 500, f'${v:.0f}', ha='center', va='bottom', 
                fontsize=11, fontweight='bold')

plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/04_impact_fumeur.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 04_impact_fumeur.png")

# ============================================================================
# 6. IMPACT OF NUMBER OF CHILDREN
# ============================================================================

print("\n6. IMPACT OF NUMBER OF CHILDREN ON CHARGES")
print("-" * 40)

children_corr = df['children'].corr(df['charges'])
print(f"Children-charges correlation: {children_corr:.3f}")

print("\nAverage charges by number of children:")
children_stats = df.groupby('children')['charges'].agg(['mean', 'median', 'count'])
print(children_stats.round(2))

# Visualization
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# Boxplot
df.boxplot(column='charges', by='children', ax=axes[0], patch_artist=True)
axes[0].set_xlabel('Number of Children', fontsize=12, fontweight='bold')
axes[0].set_ylabel('Charges ($)', fontsize=12, fontweight='bold')
axes[0].set_title('Charges by Number of Children', fontsize=14, fontweight='bold')
axes[0].get_figure().suptitle('')
axes[0].grid(True, alpha=0.3, axis='y')

# Bar plot of the means
children_means = df.groupby('children')['charges'].mean()
axes[1].bar(children_means.index.astype(str), children_means.values, 
           alpha=0.7, edgecolor='black', color='skyblue')
axes[1].set_xlabel('Number of Children', fontsize=12, fontweight='bold')
axes[1].set_ylabel('Average Charges ($)', fontsize=12, fontweight='bold')
axes[1].set_title('Average Charges by Number of Children', fontsize=14, fontweight='bold')
axes[1].grid(True, alpha=0.3, axis='y')

for i, v in enumerate(children_means.values):
    axes[1].text(i, v + 300, f'${v:.0f}', ha='center', va='bottom', 
                fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/05_impact_enfants.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 05_impact_enfants.png")

# ============================================================================
# 7. INTERACTIONS BETWEEN VARIABLES
# ============================================================================

print("\n7. INTERACTIONS BETWEEN VARIABLES")
print("-" * 40)

# Smoker × BMI interaction
print("\nSmoker × BMI interaction:")
interaction_stats = df.groupby(['smoker', 'bmi_category'])['charges'].mean().unstack()
print(interaction_stats.round(2))

# Visualization
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# Scatter plot: BMI vs Charges colored by smoker status
for smoker_status in df['smoker'].unique():
    subset = df[df['smoker'] == smoker_status]
    axes[0].scatter(subset['bmi'], subset['charges'], 
                   label=f'Smoker: {smoker_status}', alpha=0.6, s=30)
axes[0].set_xlabel('BMI', fontsize=12, fontweight='bold')
axes[0].set_ylabel('Charges ($)', fontsize=12, fontweight='bold')
axes[0].set_title('BMI × Smoker Status Interaction', fontsize=14, fontweight='bold')
axes[0].legend()
axes[0].grid(True, alpha=0.3)

# Scatter plot: Age vs Charges colored by smoker status
for smoker_status in df['smoker'].unique():
    subset = df[df['smoker'] == smoker_status]
    axes[1].scatter(subset['age'], subset['charges'],
                   label=f'Smoker: {smoker_status}', alpha=0.6, s=30)
axes[1].set_xlabel('Age', fontsize=12, fontweight='bold')
axes[1].set_ylabel('Charges ($)', fontsize=12, fontweight='bold')
axes[1].set_title('Age × Smoker Status Interaction', fontsize=14, fontweight='bold')
axes[1].legend()
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/06_interactions_variables.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 06_interactions_variables.png")

# ============================================================================
# 8. FEATURE EXPLORATION SUMMARY
# ============================================================================

print("\n" + "="*80)
print("FEATURE EXPLORATION SUMMARY")
print("="*80)

print("\nCorrelation of each factor with charges:")
print(f"1. Smoker status: Correlation = {df['smoker_encoded'].corr(df['charges']):.3f}")
print(f"2. Age: Correlation = {age_corr:.3f}")
print(f"3. BMI: Correlation = {bmi_corr:.3f}")
print(f"4. Children: Correlation = {children_corr:.3f}")

print(f"\n✓ Visualizations created: 6")
print(f"✓ Statistical tests performed: 1 (t-test)")
print(f"✓ Files saved in: {OUTPUT_DIR}/")

print("\n" + "="*80)
print("FEATURE EXPLORATION COMPLETED SUCCESSFULLY!")
print("="*80)

