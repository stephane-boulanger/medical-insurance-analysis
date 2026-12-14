"""
1. EXPLORATORY DATA ANALYSIS (EDA)
===================================

This script performs a complete exploratory analysis of the medical insurance dataset.

Objectives:
- Understand the structure of the data
- Identify the distributions of the variables
- Detect missing values and outliers
- Compute descriptive statistics
- Create initial visualizations

Author: Data Analysis Team
Date: October 2025
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Configuration
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")
pd.set_option('display.max_columns', None)

# Paths
DATA_PATH = '../data/insurance.csv'
OUTPUT_DIR = '../visualizations/eda'
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("="*80)
print("EXPLORATORY DATA ANALYSIS (EDA)")
print("="*80)

# ============================================================================
# 1. LOADING THE DATA
# ============================================================================

print("\n1. LOADING THE DATA")
print("-" * 40)

df = pd.read_csv(DATA_PATH)
print(f"✓ Dataset loaded successfully!")
print(f"  - Rows: {df.shape[0]}")
print(f"  - Columns: {df.shape[1]}")
print(f"  - Variables: {list(df.columns)}")

# ============================================================================
# 2. DATA PREVIEW
# ============================================================================

print("\n2. DATA PREVIEW")
print("-" * 40)
print("\nFirst rows:")
print(df.head(10))

print("\nLast rows:")
print(df.tail(5))

# ============================================================================
# 3. DATA TYPE INFORMATION
# ============================================================================

print("\n3. DATA TYPES")
print("-" * 40)
print(df.info())

print("\nData types by column:")
print(df.dtypes)

# ============================================================================
# 4. DESCRIPTIVE STATISTICS
# ============================================================================

print("\n4. DESCRIPTIVE STATISTICS")
print("-" * 40)

# Numerical variables
print("\nNumerical variables:")
print(df.describe())

# Categorical variables
print("\nCategorical variables:")
categorical_cols = df.select_dtypes(include=['object']).columns
for col in categorical_cols:
    print(f"\n{col.upper()}:")
    print(df[col].value_counts())
    print(f"Percentage:")
    print(df[col].value_counts(normalize=True).mul(100).round(2))

# ============================================================================
# 5. MISSING VALUES
# ============================================================================

print("\n5. MISSING VALUES ANALYSIS")
print("-" * 40)

missing = df.isnull().sum()
missing_pct = (df.isnull().sum() / len(df)) * 100

missing_df = pd.DataFrame({
    'Column': missing.index,
    'Missing Values': missing.values,
    'Percentage (%)': missing_pct.values
})

print(missing_df)

if missing.sum() == 0:
    print("\n✓ No missing values detected!")
else:
    print(f"\nTotal missing values: {missing.sum()}")

# ============================================================================
# 6. DUPLICATED VALUES
# ============================================================================

print("\n6. DUPLICATES ANALYSIS")
print("-" * 40)

duplicates = df.duplicated().sum()
print(f"Number of duplicated rows: {duplicates}")

if duplicates > 0:
    print(f"Percentage: {(duplicates/len(df))*100:.2f}%")
else:
    print("✓ No duplicates detected!")

# ============================================================================
# 7. TARGET VARIABLE ANALYSIS (CHARGES)
# ============================================================================

print("\n7. TARGET VARIABLE ANALYSIS: CHARGES")
print("-" * 40)

print(f"Mean: ${df['charges'].mean():.2f}")
print(f"Median: ${df['charges'].median():.2f}")
print(f"Standard deviation: ${df['charges'].std():.2f}")
print(f"Minimum: ${df['charges'].min():.2f}")
print(f"Maximum: ${df['charges'].max():.2f}")
print(f"Skewness: {df['charges'].skew():.2f}")
print(f"Kurtosis: {df['charges'].kurtosis():.2f}")

# Quartiles
print(f"\nQuartiles:")
print(f"  Q1 (25%): ${df['charges'].quantile(0.25):.2f}")
print(f"  Q2 (50%): ${df['charges'].quantile(0.50):.2f}")
print(f"  Q3 (75%): ${df['charges'].quantile(0.75):.2f}")

# ============================================================================
# 8. OUTLIER DETECTION
# ============================================================================

print("\n8. OUTLIER DETECTION (IQR method)")
print("-" * 40)

for col in ['age', 'bmi', 'charges']:
    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR
    
    outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
    
    print(f"\n{col.upper()}:")
    print(f"  Q1: {Q1:.2f}")
    print(f"  Q3: {Q3:.2f}")
    print(f"  IQR: {IQR:.2f}")
    print(f"  Bounds: [{lower_bound:.2f}, {upper_bound:.2f}]")
    print(f"  Outliers: {len(outliers)} ({len(outliers)/len(df)*100:.2f}%)")

# ============================================================================
# 9. EDA VISUALIZATIONS
# ============================================================================

print("\n9. GENERATING VISUALIZATIONS")
print("-" * 40)

# Visualization 1: Distribution of the target variable
fig, axes = plt.subplots(1, 3, figsize=(18, 5))

# Histogram
axes[0].hist(df['charges'], bins=50, edgecolor='black', alpha=0.7, color='steelblue')
axes[0].axvline(df['charges'].mean(), color='red', linestyle='--', linewidth=2, 
                label=f'Mean: ${df["charges"].mean():.0f}')
axes[0].axvline(df['charges'].median(), color='green', linestyle='--', linewidth=2,
                label=f'Median: ${df["charges"].median():.0f}')
axes[0].set_xlabel('Charges ($)', fontsize=12, fontweight='bold')
axes[0].set_ylabel('Frequency', fontsize=12, fontweight='bold')
axes[0].set_title('Distribution of Medical Charges', fontsize=14, fontweight='bold')
axes[0].legend()
axes[0].grid(True, alpha=0.3)

# Boxplot
axes[1].boxplot(df['charges'], vert=True, patch_artist=True,
                boxprops=dict(facecolor='lightblue', alpha=0.7))
axes[1].set_ylabel('Charges ($)', fontsize=12, fontweight='bold')
axes[1].set_title('Boxplot of Charges', fontsize=14, fontweight='bold')
axes[1].grid(True, alpha=0.3, axis='y')

# Log distribution
axes[2].hist(np.log10(df['charges']), bins=50, edgecolor='black', alpha=0.7, color='coral')
axes[2].set_xlabel('Log10(Charges)', fontsize=12, fontweight='bold')
axes[2].set_ylabel('Frequency', fontsize=12, fontweight='bold')
axes[2].set_title('Log Distribution of Charges', fontsize=14, fontweight='bold')
axes[2].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/01_distribution_charges.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 01_distribution_charges.png")

# Visualization 2: Distribution of numerical variables
fig, axes = plt.subplots(2, 3, figsize=(18, 10))
axes = axes.flatten()

numerical_cols = ['age', 'bmi', 'children']
colors = ['skyblue', 'lightgreen', 'salmon']

for idx, (col, color) in enumerate(zip(numerical_cols, colors)):
    # Histogram
    axes[idx].hist(df[col], bins=30, edgecolor='black', alpha=0.7, color=color)
    axes[idx].axvline(df[col].mean(), color='red', linestyle='--', linewidth=2,
                     label=f'Mean: {df[col].mean():.2f}')
    axes[idx].set_xlabel(col.upper(), fontsize=12, fontweight='bold')
    axes[idx].set_ylabel('Frequency', fontsize=12, fontweight='bold')
    axes[idx].set_title(f'Distribution: {col.upper()}', fontsize=12, fontweight='bold')
    axes[idx].legend()
    axes[idx].grid(True, alpha=0.3)
    
    # Boxplot
    axes[idx + 3].boxplot(df[col], vert=True, patch_artist=True,
                         boxprops=dict(facecolor=color, alpha=0.7))
    axes[idx + 3].set_ylabel(col.upper(), fontsize=12, fontweight='bold')
    axes[idx + 3].set_title(f'Boxplot: {col.upper()}', fontsize=12, fontweight='bold')
    axes[idx + 3].grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/02_distribution_variables_numeriques.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 02_distribution_variables_numeriques.png")

# Visualization 3: Distribution of categorical variables
fig, axes = plt.subplots(1, 3, figsize=(18, 5))

categorical_cols = ['sex', 'smoker', 'region']
colors_cat = ['lightblue', 'lightcoral', 'lightgreen']

for idx, (col, color) in enumerate(zip(categorical_cols, colors_cat)):
    counts = df[col].value_counts()
    axes[idx].bar(counts.index, counts.values, edgecolor='black', alpha=0.7, color=color)
    axes[idx].set_xlabel(col.upper(), fontsize=12, fontweight='bold')
    axes[idx].set_ylabel('Number of observations', fontsize=12, fontweight='bold')
    axes[idx].set_title(f'Distribution: {col.upper()}', fontsize=14, fontweight='bold')
    axes[idx].grid(True, alpha=0.3, axis='y')
    
    # Add the values on the bars
    for i, v in enumerate(counts.values):
        axes[idx].text(i, v + max(counts.values)*0.02, str(v), 
                      ha='center', va='bottom', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/03_distribution_variables_categorielles.png', dpi=300, bbox_inches='tight')
plt.close()
print("✓ Saved: 03_distribution_variables_categorielles.png")

# ============================================================================
# 10. EDA SUMMARY
# ============================================================================

print("\n" + "="*80)
print("EXPLORATORY ANALYSIS SUMMARY")
print("="*80)

print(f"\n✓ Dataset: {df.shape[0]} rows × {df.shape[1]} columns")
print(f"✓ Missing values: {missing.sum()}")
print(f"✓ Duplicates: {duplicates}")
print(f"✓ Numerical variables: {len(df.select_dtypes(include=[np.number]).columns)}")
print(f"✓ Categorical variables: {len(categorical_cols)}")
print(f"✓ Visualizations created: 3")
print(f"\n✓ Files saved in: {OUTPUT_DIR}/")

print("\n" + "="*80)
print("EDA COMPLETED SUCCESSFULLY!")
print("="*80)

