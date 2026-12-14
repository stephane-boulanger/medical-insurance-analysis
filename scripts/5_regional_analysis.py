"""
5. REGIONAL ANALYSIS (BONUS)
==============================

This script performs a detailed regional analysis of insurance costs.

Objectives:
- Compare charges across regions
- Identify regional factors
- Run statistical tests (ANOVA)
- Create regional visualizations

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
sns.set_palette("Set2")

# Paths
DATA_PATH = '../data/insurance_clean.csv'
OUTPUT_DIR = '../visualizations/regional'
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("="*80)
print("REGIONAL ANALYSIS OF INSURANCE COSTS (BONUS)")
print("="*80)

# ============================================================================
# 1. LOADING THE DATA
# ============================================================================

print("\n1. LOADING THE DATA")
print("-" * 40)

df = pd.read_csv(DATA_PATH)
print(f"✓ Dataset loaded: {df.shape[0]} rows × {df.shape[1]} columns")

# ============================================================================
# 2. STATISTICS BY REGION
# ============================================================================

print("\n2. CHARGES STATISTICS BY REGION")
print("-" * 40)

regional_stats = df.groupby('region')['charges'].agg([
    ('Count', 'count'),
    ('Mean', 'mean'),
    ('Median', 'median'),
    ('Std Dev', 'std'),
    ('Minimum', 'min'),
    ('Maximum', 'max')
]).round(2)

print(regional_stats)

# ============================================================================
# 3. TEST ANOVA
# ============================================================================

print("\n3. ANOVA ANALYSIS (ANALYSIS OF VARIANCE)")
print("-" * 40)

# Prepare the data for ANOVA
groups = [df[df['region'] == region]['charges'].values 
          for region in df['region'].unique()]
f_stat, p_value = stats.f_oneway(*groups)

print(f"ANOVA test:")
print(f"  F-statistic: {f_stat:.4f}")
print(f"  p-value: {p_value:.4e}")
print(f"  Conclusion: {'Regional means are significantly different' if p_value < 0.05 else 'No significant difference between regions'}")

# ============================================================================
# 4. DETAILED ANALYSIS BY REGION
# ============================================================================

print("\n4. DETAILED ANALYSIS BY REGION")
print("-" * 40)

for region in df['region'].unique():
    region_data = df[df['region'] == region]
    
    print(f"\n{region.upper()}:")
    print(f"  - Number of observations: {len(region_data)}")
    print(f"  - Average charges: ${region_data['charges'].mean():.2f}")
    print(f"  - Average age: {region_data['age'].mean():.1f} years")
    print(f"  - Average BMI: {region_data['bmi'].mean():.2f}")
    print(f"  - Smoker proportion: {(region_data['smoker'] == 'yes').sum() / len(region_data) * 100:.1f}%")
    print(f"  - Average number of children: {region_data['children'].mean():.2f}")
    print(f"  - Male/Female split: {(region_data['sex'] == 'male').sum()} M / {(region_data['sex'] == 'female').sum()} F")

# ============================================================================
# 5. REGIONAL VISUALIZATIONS
# ============================================================================

print("\n5. GENERATING THE REGIONAL VISUALIZATIONS")
print("-" * 40)

# Visualization 1: Regional overview
fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# Boxplot of charges by region
region_charges = [df[df['region'] == region]['charges'].values 
                 for region in df['region'].unique()]
bp = axes[0, 0].boxplot(region_charges, tick_labels=df['region'].unique(), patch_artist=True)
for patch, color in zip(bp['boxes'], sns.color_palette("Set2", 4)):
    patch.set_facecolor(color)
axes[0, 0].set_xlabel('Region', fontsize=12, fontweight='bold')
axes[0, 0].set_ylabel('Charges ($)', fontsize=12, fontweight='bold')
axes[0, 0].set_title('Distribution of Charges by Region', fontsize=14, fontweight='bold')
axes[0, 0].tick_params(axis='x', rotation=45)
axes[0, 0].grid(True, alpha=0.3, axis='y')

# Bar plot of the means
region_means = df.groupby('region')['charges'].mean().sort_values(ascending=False)
bars = axes[0, 1].bar(region_means.index, region_means.values, 
                     color=sns.color_palette("Set2", 4), alpha=0.7, edgecolor='black')
axes[0, 1].set_xlabel('Region', fontsize=12, fontweight='bold')
axes[0, 1].set_ylabel('Average Charges ($)', fontsize=12, fontweight='bold')
axes[0, 1].set_title('Average Charges by Region', fontsize=14, fontweight='bold')
axes[0, 1].tick_params(axis='x', rotation=45)
axes[0, 1].grid(True, alpha=0.3, axis='y')

for i, v in enumerate(region_means.values):
    axes[0, 1].text(i, v + 200, f'${v:.0f}', ha='center', va='bottom', 
                   fontsize=10, fontweight='bold')

# Violin plot
sns.violinplot(data=df, x='region', y='charges', ax=axes[1, 0], palette="Set2")
axes[1, 0].set_xlabel('Region', fontsize=12, fontweight='bold')
axes[1, 0].set_ylabel('Charges ($)', fontsize=12, fontweight='bold')
axes[1, 0].set_title('Detailed Distribution of Charges by Region', 
                    fontsize=14, fontweight='bold')
axes[1, 0].tick_params(axis='x', rotation=45)

# Pie chart of the breakdown
region_counts = df['region'].value_counts()
axes[1, 1].pie(region_counts.values, labels=region_counts.index, autopct='%1.1f%%',
              startangle=90, colors=sns.color_palette("Set2", 4))
axes[1, 1].set_title('Breakdown of Observations by Region', 
                    fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/01_analyse_regionale_overview.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 01_analyse_regionale_overview.png")

# Visualization 2: Multivariate regional comparisons
fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# Average age by region
age_by_region = df.groupby('region')['age'].mean().sort_values()
axes[0, 0].barh(age_by_region.index, age_by_region.values, alpha=0.7, 
               edgecolor='black', color='skyblue')
axes[0, 0].set_xlabel('Average Age', fontsize=12, fontweight='bold')
axes[0, 0].set_ylabel('Region', fontsize=12, fontweight='bold')
axes[0, 0].set_title('Average Age by Region', fontsize=14, fontweight='bold')
axes[0, 0].grid(True, alpha=0.3, axis='x')

# Average BMI by region
bmi_by_region = df.groupby('region')['bmi'].mean().sort_values()
axes[0, 1].barh(bmi_by_region.index, bmi_by_region.values, alpha=0.7,
               edgecolor='black', color='coral')
axes[0, 1].set_xlabel('Average BMI', fontsize=12, fontweight='bold')
axes[0, 1].set_ylabel('Region', fontsize=12, fontweight='bold')
axes[0, 1].set_title('Average BMI by Region', fontsize=14, fontweight='bold')
axes[0, 1].grid(True, alpha=0.3, axis='x')

# Smoker proportion by region
smoker_by_region = df.groupby('region')['smoker'].apply(
    lambda x: (x == 'yes').sum() / len(x) * 100).sort_values()
axes[1, 0].barh(smoker_by_region.index, smoker_by_region.values, alpha=0.7,
               edgecolor='black', color='lightcoral')
axes[1, 0].set_xlabel('Smoker Proportion (%)', fontsize=12, fontweight='bold')
axes[1, 0].set_ylabel('Region', fontsize=12, fontweight='bold')
axes[1, 0].set_title('Smoker Proportion by Region', fontsize=14, fontweight='bold')
axes[1, 0].grid(True, alpha=0.3, axis='x')

# Average number of children by region
children_by_region = df.groupby('region')['children'].mean().sort_values()
axes[1, 1].barh(children_by_region.index, children_by_region.values, alpha=0.7,
               edgecolor='black', color='lightgreen')
axes[1, 1].set_xlabel('Average Number of Children', fontsize=12, fontweight='bold')
axes[1, 1].set_ylabel('Region', fontsize=12, fontweight='bold')
axes[1, 1].set_title('Average Number of Children by Region', fontsize=14, fontweight='bold')
axes[1, 1].grid(True, alpha=0.3, axis='x')

plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/02_comparaisons_regionales.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 02_comparaisons_regionales.png")

# Visualization 3: Region × smoker heatmap
pivot_table = df.pivot_table(values='charges', index='region', columns='smoker', aggfunc='mean')

plt.figure(figsize=(10, 6))
sns.heatmap(pivot_table, annot=True, fmt='.0f', cmap='YlOrRd', linewidths=1,
           cbar_kws={'label': 'Average Charges ($)'})
plt.title('Average Charges by Region and Smoker Status', fontsize=16, fontweight='bold', pad=20)
plt.xlabel('Smoker Status', fontsize=12, fontweight='bold')
plt.ylabel('Region', fontsize=12, fontweight='bold')
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/03_heatmap_region_fumeur.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 03_heatmap_region_fumeur.png")

# ============================================================================
# 6. SUMMARY OF THE REGIONAL ANALYSIS
# ============================================================================

print("\n" + "="*80)
print("SUMMARY OF THE REGIONAL ANALYSIS")
print("="*80)

print(f"\n✓ Regions analyzed: {df['region'].nunique()}")
print(f"✓ ANOVA test performed: {'Significant differences' if p_value < 0.05 else 'No significant difference'}")
print(f"✓ Most expensive region: {region_means.index[0]} (${region_means.values[0]:.2f})")
print(f"✓ Least expensive region: {region_means.index[-1]} (${region_means.values[-1]:.2f})")
print(f"✓ Maximum gap: ${region_means.values[0] - region_means.values[-1]:.2f}")
print(f"✓ Visualizations created: 3")
print(f"✓ Files saved in: {OUTPUT_DIR}/")

print("\n" + "="*80)
print("REGIONAL ANALYSIS COMPLETED SUCCESSFULLY!")
print("="*80)

