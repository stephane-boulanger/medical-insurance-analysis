"""
2. DATA PREPROCESSING
======================

This script performs the preprocessing and cleaning of the data.

Objectives:
- Handle missing values (if present)
- Encode categorical variables
- Scale numerical variables
- Create new features
- Save the cleaned dataset

Author: Data Analysis Team
Date: October 2025
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
import os

# Configuration
pd.set_option('display.max_columns', None)

# Paths
DATA_PATH = '../data/insurance.csv'
OUTPUT_PATH = '../data/insurance_clean.csv'

print("="*80)
print("DATA PREPROCESSING")
print("="*80)

# ============================================================================
# 1. LOADING THE DATA
# ============================================================================

print("\n1. LOADING THE DATA")
print("-" * 40)

df = pd.read_csv(DATA_PATH)
print(f"✓ Dataset loaded: {df.shape[0]} rows × {df.shape[1]} columns")

# Create a copy for preprocessing
df_clean = df.copy()

# ============================================================================
# 2. HANDLING MISSING VALUES
# ============================================================================

print("\n2. HANDLING MISSING VALUES")
print("-" * 40)

missing_before = df_clean.isnull().sum().sum()
print(f"Missing values before treatment: {missing_before}")

if missing_before > 0:
    print("\nImputation strategy:")
    
    # For numerical variables: fill with the median
    numerical_cols = df_clean.select_dtypes(include=[np.number]).columns
    for col in numerical_cols:
        if df_clean[col].isnull().sum() > 0:
            median_val = df_clean[col].median()
            df_clean[col] = df_clean[col].fillna(median_val)
            print(f"  - {col}: filled with the median ({median_val:.2f})")
    
    # For categorical variables: fill with the mode
    categorical_cols = df_clean.select_dtypes(exclude=[np.number]).columns
    for col in categorical_cols:
        if df_clean[col].isnull().sum() > 0:
            mode_val = df_clean[col].mode()[0]
            df_clean[col] = df_clean[col].fillna(mode_val)
            print(f"  - {col}: filled with the mode ({mode_val})")
    
    missing_after = df_clean.isnull().sum().sum()
    print(f"\nMissing values after treatment: {missing_after}")
else:
    print("✓ No missing values detected!")

# ============================================================================
# 3. REMOVING DUPLICATES
# ============================================================================

print("\n3. REMOVING DUPLICATES")
print("-" * 40)

duplicates_before = df_clean.duplicated().sum()
print(f"Duplicates before treatment: {duplicates_before}")

if duplicates_before > 0:
    df_clean.drop_duplicates(inplace=True)
    duplicates_after = df_clean.duplicated().sum()
    print(f"Duplicates after treatment: {duplicates_after}")
    print(f"✓ {duplicates_before} duplicates removed")
else:
    print("✓ No duplicates detected!")

# ============================================================================
# 4. ENCODING CATEGORICAL VARIABLES
# ============================================================================

print("\n4. ENCODING CATEGORICAL VARIABLES")
print("-" * 40)

# Label Encoding to create encoded versions
label_encoders = {}
categorical_cols = ['sex', 'smoker', 'region']

for col in categorical_cols:
    le = LabelEncoder()
    df_clean[f'{col}_encoded'] = le.fit_transform(df_clean[col])
    label_encoders[col] = le
    
    print(f"\n{col.upper()}:")
    mapping = dict(zip(le.classes_, le.transform(le.classes_)))
    for key, value in mapping.items():
        print(f"  {key} -> {value}")

# One-Hot Encoding (create binary columns)
print("\nOne-Hot Encoding:")
df_encoded = pd.get_dummies(df_clean, columns=['sex', 'smoker', 'region'], 
                            prefix=['sex', 'smoker', 'region'], drop_first=False)

print(f"✓ New columns created: {df_encoded.shape[1] - df_clean.shape[1]}")

# Merge the encoded columns into df_clean
for col in df_encoded.columns:
    if col not in df_clean.columns:
        df_clean[col] = df_encoded[col]

# ============================================================================
# 5. SCALING NUMERICAL VARIABLES
# ============================================================================

print("\n5. SCALING NUMERICAL VARIABLES")
print("-" * 40)

# Select the variables to scale
numerical_cols_to_scale = ['age', 'bmi', 'children', 'charges']

# Create the scaler
scaler = StandardScaler()

# Scale and create new columns
scaled_data = scaler.fit_transform(df_clean[numerical_cols_to_scale])
scaled_df = pd.DataFrame(scaled_data, 
                         columns=[f'{col}_scaled' for col in numerical_cols_to_scale],
                         index=df_clean.index)

# Add the scaled columns
df_clean = pd.concat([df_clean, scaled_df], axis=1)

print("✓ Variables scaled (StandardScaler):")
for col in numerical_cols_to_scale:
    print(f"  - {col} -> {col}_scaled")

print("\nStatistics after scaling:")
print(scaled_df.describe().round(3))

# ============================================================================
# 6. CREATING NEW FEATURES
# ============================================================================

print("\n6. CREATING NEW FEATURES")
print("-" * 40)

# Feature 1: Age categories
df_clean['age_category'] = pd.cut(df_clean['age'], 
                                  bins=[0, 25, 35, 45, 55, 100],
                                  labels=['18-25', '26-35', '36-45', '46-55', '56+'])
print("✓ age_category: 5 categories (18-25, 26-35, 36-45, 46-55, 56+)")

# Feature 2: BMI categories
df_clean['bmi_category'] = pd.cut(df_clean['bmi'],
                                  bins=[0, 18.5, 25, 30, 35, 100],
                                  labels=['Underweight', 'Normal', 'Overweight', 'Obese', 'Extremely Obese'])
print("✓ bmi_category: 5 categories (Underweight, Normal, Overweight, Obese, Extremely Obese)")

# Feature 3: Smoker × BMI interaction
df_clean['smoker_bmi_interaction'] = df_clean['smoker_encoded'] * df_clean['bmi']
print("✓ smoker_bmi_interaction: Interaction between smoker status and BMI")

# Feature 4: Charges categories
df_clean['charges_category'] = pd.cut(df_clean['charges'],
                                      bins=[0, 5000, 10000, 20000, 100000],
                                      labels=['Low', 'Medium', 'High', 'Very High'])
print("✓ charges_category: 4 categories (Low, Medium, High, Very High)")

# Feature 5: Overweight indicator
df_clean['is_overweight'] = (df_clean['bmi'] >= 25).astype(int)
print("✓ is_overweight: Binary indicator (BMI >= 25)")

# Feature 6: Large family indicator
df_clean['has_many_children'] = (df_clean['children'] >= 3).astype(int)
print("✓ has_many_children: Binary indicator (>= 3 children)")

# Feature 7: Composite risk score
df_clean['risk_score'] = 0
df_clean.loc[df_clean['smoker'] == 'yes', 'risk_score'] += 3
df_clean.loc[df_clean['bmi'] >= 30, 'risk_score'] += 2
df_clean.loc[df_clean['age'] >= 50, 'risk_score'] += 1
print("✓ risk_score: Composite risk score (0-6)")

print(f"\nTotal new features created: 7")

# ============================================================================
# 7. VERIFYING THE CLEANED DATA
# ============================================================================

print("\n7. VERIFYING THE CLEANED DATA")
print("-" * 40)

print(f"\nFinal dimensions: {df_clean.shape[0]} rows × {df_clean.shape[1]} columns")
print(f"Missing values: {df_clean.isnull().sum().sum()}")
print(f"Duplicates: {df_clean.duplicated().sum()}")

print("\nPreview of the new columns:")
new_cols = [col for col in df_clean.columns if col not in df.columns]
print(f"Number of new columns: {len(new_cols)}")
print(f"Columns: {new_cols[:10]}...")  # Show the first 10

# ============================================================================
# 8. SAVING THE CLEANED DATASET
# ============================================================================

print("\n8. SAVING THE CLEANED DATASET")
print("-" * 40)

df_clean.to_csv(OUTPUT_PATH, index=False)
print(f"✓ Cleaned dataset saved: {OUTPUT_PATH}")
print(f"  File size: {os.path.getsize(OUTPUT_PATH) / 1024:.2f} KB")

# Also save a version with only the essential columns
essential_cols = ['age', 'sex', 'bmi', 'children', 'smoker', 'region', 'charges',
                  'age_category', 'bmi_category', 'charges_category', 'risk_score']
df_essential = df_clean[essential_cols]
essential_path = '../data/insurance_clean_essential.csv'
df_essential.to_csv(essential_path, index=False)
print(f"✓ Essential version saved: {essential_path}")

# ============================================================================
# 9. PREPROCESSING SUMMARY
# ============================================================================

print("\n" + "="*80)
print("PREPROCESSING SUMMARY")
print("="*80)

print(f"\n✓ Original dataset: {df.shape[0]} × {df.shape[1]}")
print(f"✓ Cleaned dataset: {df_clean.shape[0]} × {df_clean.shape[1]}")
print(f"✓ New features: {len(new_cols)}")
print(f"✓ Encoded variables: {len(categorical_cols)}")
print(f"✓ Scaled variables: {len(numerical_cols_to_scale)}")
print(f"\n✓ Files generated:")
print(f"  - {OUTPUT_PATH}")
print(f"  - {essential_path}")

print("\n" + "="*80)
print("PREPROCESSING COMPLETED SUCCESSFULLY!")
print("="*80)

# Show a final preview
print("\nPreview of the cleaned dataset:")
print(df_clean.head())

