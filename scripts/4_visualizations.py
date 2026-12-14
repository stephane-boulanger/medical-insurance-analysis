"""
4. VISUALIZATIONS
==================

This script creates advanced visualizations with Matplotlib and Seaborn.

Objectives:
- Create professional, informative visualizations
- Use matplotlib and seaborn for different chart types
- Generate visual dashboards
- Communicate insights effectively

Author: Data Analysis Team
Date: October 2025
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Configuration
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("Set2")
sns.set_context("notebook", font_scale=1.1)

# Paths
DATA_PATH = '../data/insurance_clean.csv'
OUTPUT_DIR = '../visualizations/features'
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("="*80)
print("CREATING VISUALIZATIONS WITH MATPLOTLIB AND SEABORN")
print("="*80)

# ============================================================================
# 1. LOADING THE DATA
# ============================================================================

print("\n1. LOADING THE DATA")
print("-" * 40)

df = pd.read_csv(DATA_PATH)
print(f"✓ Dataset loaded: {df.shape[0]} rows × {df.shape[1]} columns")

# ============================================================================
# 2. PAIRPLOT - OVERVIEW OF RELATIONSHIPS
# ============================================================================

print("\n2. CREATING THE PAIRPLOT")
print("-" * 40)

# Select the key variables
pairplot_vars = ['age', 'bmi', 'children', 'charges']

# Create the pairplot with seaborn
print("Generating the pairplot (may take a few seconds)...")
pairplot = sns.pairplot(df[pairplot_vars + ['smoker']], hue='smoker',
                        diag_kind='kde', plot_kws={'alpha': 0.6},
                        palette=['lightgreen', 'lightcoral'])
pairplot.fig.suptitle('Relationships Between Variables (colored by Smoker Status)', 
                     y=1.02, fontsize=16, fontweight='bold')
plt.savefig(f'{OUTPUT_DIR}/07_pairplot_relations.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 07_pairplot_relations.png")

# ============================================================================
# 3. HEATMAP OF CHARGES BY CATEGORY
# ============================================================================

print("\n3. CREATING THE HEATMAPS")
print("-" * 40)

# Heatmap: Age × BMI
pivot_age_bmi = df.pivot_table(values='charges', index='age_category', 
                               columns='bmi_category', aggfunc='mean')

plt.figure(figsize=(12, 6))
sns.heatmap(pivot_age_bmi, annot=True, fmt='.0f', cmap='YlOrRd',
            linewidths=1, cbar_kws={'label': 'Average Charges ($)'})
plt.title('Average Charges by Age and BMI', fontsize=16, fontweight='bold', pad=20)
plt.xlabel('BMI Category', fontsize=12, fontweight='bold')
plt.ylabel('Age Category', fontsize=12, fontweight='bold')
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/08_heatmap_age_bmi.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 08_heatmap_age_bmi.png")

# ============================================================================
# 4. COMPARATIVE VIOLIN PLOTS
# ============================================================================

print("\n4. CREATING THE VIOLIN PLOTS")
print("-" * 40)

fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# Violin plot 1: Charges by sex
sns.violinplot(data=df, x='sex', y='charges', ax=axes[0, 0], palette='Set2')
axes[0, 0].set_title('Distribution of Charges by Sex', fontsize=14, fontweight='bold')
axes[0, 0].set_xlabel('Sex', fontsize=12, fontweight='bold')
axes[0, 0].set_ylabel('Charges ($)', fontsize=12, fontweight='bold')

# Violin plot 2: Charges by region
sns.violinplot(data=df, x='region', y='charges', ax=axes[0, 1], palette='Set3')
axes[0, 1].set_title('Distribution of Charges by Region', fontsize=14, fontweight='bold')
axes[0, 1].set_xlabel('Region', fontsize=12, fontweight='bold')
axes[0, 1].set_ylabel('Charges ($)', fontsize=12, fontweight='bold')
axes[0, 1].tick_params(axis='x', rotation=45)

# Violin plot 3: Charges by age category
sns.violinplot(data=df, x='age_category', y='charges', ax=axes[1, 0], palette='viridis')
axes[1, 0].set_title('Distribution of Charges by Age Category', 
                     fontsize=14, fontweight='bold')
axes[1, 0].set_xlabel('Age Category', fontsize=12, fontweight='bold')
axes[1, 0].set_ylabel('Charges ($)', fontsize=12, fontweight='bold')
axes[1, 0].tick_params(axis='x', rotation=45)

# Violin plot 4: Charges by BMI category
sns.violinplot(data=df, x='bmi_category', y='charges', ax=axes[1, 1], palette='coolwarm')
axes[1, 1].set_title('Distribution of Charges by BMI Category',
                     fontsize=14, fontweight='bold')
axes[1, 1].set_xlabel('BMI Category', fontsize=12, fontweight='bold')
axes[1, 1].set_ylabel('Charges ($)', fontsize=12, fontweight='bold')
axes[1, 1].tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/09_violin_plots_comparatifs.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 09_violin_plots_comparatifs.png")

# ============================================================================
# 5. SWARM PLOTS TO VISUALIZE DISTRIBUTIONS
# ============================================================================

print("\n5. CREATING THE SWARM PLOTS")
print("-" * 40)

fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# Swarm plot 1: Children (small dataset, suited to a swarm plot)
sns.swarmplot(data=df, x='children', y='charges', hue='smoker', ax=axes[0],
             palette=['lightgreen', 'lightcoral'], alpha=0.6)
axes[0].set_title('Distribution of Charges by Number of Children and Smoker Status',
                 fontsize=14, fontweight='bold')
axes[0].set_xlabel('Number of Children', fontsize=12, fontweight='bold')
axes[0].set_ylabel('Charges ($)', fontsize=12, fontweight='bold')
axes[0].legend(title='Smoker', loc='upper right')

# Strip plot 2: Sex
sns.stripplot(data=df, x='sex', y='charges', hue='smoker', ax=axes[1],
             palette=['lightgreen', 'lightcoral'], alpha=0.5, dodge=True)
axes[1].set_title('Distribution of Charges by Sex and Smoker Status',
                 fontsize=14, fontweight='bold')
axes[1].set_xlabel('Sex', fontsize=12, fontweight='bold')
axes[1].set_ylabel('Charges ($)', fontsize=12, fontweight='bold')
axes[1].legend(title='Smoker', loc='upper right')

plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/10_swarm_strip_plots.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 10_swarm_strip_plots.png")

# ============================================================================
# 6. JOINTPLOT - DETAILED RELATIONSHIP
# ============================================================================

print("\n6. CREATING THE JOINTPLOTS")
print("-" * 40)

# Jointplot: Age vs Charges
joint_age = sns.jointplot(data=df, x='age', y='charges', kind='reg',
                          height=8, color='steelblue')
joint_age.fig.suptitle('Detailed Relationship: Age vs Charges', 
                       y=1.02, fontsize=16, fontweight='bold')
plt.savefig(f'{OUTPUT_DIR}/11_jointplot_age_charges.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 11_jointplot_age_charges.png")

# Jointplot: BMI vs Charges
joint_bmi = sns.jointplot(data=df, x='bmi', y='charges', kind='hex',
                          height=8, cmap='YlOrRd')
joint_bmi.fig.suptitle('Detailed Relationship: BMI vs Charges',
                       y=1.02, fontsize=16, fontweight='bold')
plt.savefig(f'{OUTPUT_DIR}/12_jointplot_bmi_charges.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 12_jointplot_bmi_charges.png")

# ============================================================================
# 7. FACETGRID - MULTIPLE VISUALIZATIONS
# ============================================================================

print("\n7. CREATING THE FACETGRIDS")
print("-" * 40)

# FacetGrid: Distribution of charges by region and smoker status
g = sns.FacetGrid(df, col='region', hue='smoker', height=4, aspect=1.2,
                 palette=['lightgreen', 'lightcoral'])
g.map(plt.hist, 'charges', bins=30, alpha=0.7, edgecolor='black')
g.add_legend(title='Smoker')
g.fig.suptitle('Distribution of Charges by Region and Smoker Status',
              y=1.02, fontsize=16, fontweight='bold')
plt.savefig(f'{OUTPUT_DIR}/13_facetgrid_region_smoker.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 13_facetgrid_region_smoker.png")

# ============================================================================
# 8. BARPLOTS WITH ERROR BARS
# ============================================================================

print("\n8. CREATING THE BARPLOTS WITH ERROR BARS")
print("-" * 40)

fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# Barplot 1: Average charges by region with standard deviation
sns.barplot(data=df, x='region', y='charges', ax=axes[0], 
           palette='Set2', ci='sd', capsize=0.1)
axes[0].set_title('Average Charges by Region (with standard deviation)',
                 fontsize=14, fontweight='bold')
axes[0].set_xlabel('Region', fontsize=12, fontweight='bold')
axes[0].set_ylabel('Average Charges ($)', fontsize=12, fontweight='bold')
axes[0].tick_params(axis='x', rotation=45)
axes[0].grid(True, alpha=0.3, axis='y')

# Barplot 2: Average charges by age category and sex
sns.barplot(data=df, x='age_category', y='charges', hue='sex', ax=axes[1],
           palette='Set1', ci='sd', capsize=0.1)
axes[1].set_title('Average Charges by Age and Sex (with standard deviation)',
                 fontsize=14, fontweight='bold')
axes[1].set_xlabel('Age Category', fontsize=12, fontweight='bold')
axes[1].set_ylabel('Average Charges ($)', fontsize=12, fontweight='bold')
axes[1].tick_params(axis='x', rotation=45)
axes[1].legend(title='Sex')
axes[1].grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/14_barplots_with_errors.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 14_barplots_with_errors.png")

# ============================================================================
# 9. COUNTPLOTS - CATEGORICAL DISTRIBUTIONS
# ============================================================================

print("\n9. CREATING THE COUNTPLOTS")
print("-" * 40)

fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# Countplot 1: Distribution by sex and smoker
sns.countplot(data=df, x='sex', hue='smoker', ax=axes[0, 0],
             palette=['lightgreen', 'lightcoral'])
axes[0, 0].set_title('Distribution by Sex and Smoker Status',
                    fontsize=14, fontweight='bold')
axes[0, 0].set_xlabel('Sex', fontsize=12, fontweight='bold')
axes[0, 0].set_ylabel('Number of Observations', fontsize=12, fontweight='bold')
axes[0, 0].legend(title='Smoker')

# Countplot 2: Distribution by region
sns.countplot(data=df, x='region', ax=axes[0, 1], palette='Set3')
axes[0, 1].set_title('Distribution by Region', fontsize=14, fontweight='bold')
axes[0, 1].set_xlabel('Region', fontsize=12, fontweight='bold')
axes[0, 1].set_ylabel('Number of Observations', fontsize=12, fontweight='bold')
axes[0, 1].tick_params(axis='x', rotation=45)

# Countplot 3: Distribution by BMI category
sns.countplot(data=df, x='bmi_category', ax=axes[1, 0], palette='viridis')
axes[1, 0].set_title('Distribution by BMI Category', fontsize=14, fontweight='bold')
axes[1, 0].set_xlabel('BMI Category', fontsize=12, fontweight='bold')
axes[1, 0].set_ylabel('Number of Observations', fontsize=12, fontweight='bold')
axes[1, 0].tick_params(axis='x', rotation=45)

# Countplot 4: Distribution by risk score
sns.countplot(data=df, x='risk_score', ax=axes[1, 1], palette='coolwarm')
axes[1, 1].set_title('Distribution by Risk Score', fontsize=14, fontweight='bold')
axes[1, 1].set_xlabel('Risk Score', fontsize=12, fontweight='bold')
axes[1, 1].set_ylabel('Number of Observations', fontsize=12, fontweight='bold')

plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/15_countplots_distributions.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 15_countplots_distributions.png")

# ============================================================================
# 10. SUMMARY OF THE VISUALIZATIONS
# ============================================================================

print("\n" + "="*80)
print("SUMMARY OF THE VISUALIZATIONS CREATED")
print("="*80)

print("\nVisualization types with Matplotlib and Seaborn:")
print("  ✓ Pairplot - Multivariate relationships")
print("  ✓ Heatmap - Charges by category")
print("  ✓ Violin plots - Comparative distributions")
print("  ✓ Swarm/Strip plots - Detailed distributions")
print("  ✓ Jointplots - Detailed bivariate relationships")
print("  ✓ FacetGrid - Multiple visualizations")
print("  ✓ Barplots with error bars - Comparisons with uncertainty")
print("  ✓ Countplots - Categorical distributions")

print(f"\n✓ Total visualizations created: 9")
print(f"✓ Files saved in: {OUTPUT_DIR}/")

print("\n" + "="*80)
print("VISUALIZATIONS COMPLETED SUCCESSFULLY!")
print("="*80)

