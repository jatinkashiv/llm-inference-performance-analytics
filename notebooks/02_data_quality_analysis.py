
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.services.data_loader import load_benchmark_data


# Load existing dataset
df = load_benchmark_data()

print("\n========== DATA QUALITY ANALYSIS ==========")

# 1. Dataset overview
print("\n1. Dataset Shape:")
print(df.shape)

# 2. Missing values
print("\n2. Missing Values:")
missing = df.isnull().sum()
print(missing[missing > 0] if missing.any() else "No missing values found.")

# 3. Duplicate records
print("\n3. Duplicate Records:")
print("Total duplicates:", df.duplicated().sum())

# 4. Check infinite values in numeric columns
print("\n4. Infinite Values:")
numeric_df = df.select_dtypes(include=np.number)

infinite_counts = pd.Series(
    np.isinf(numeric_df).sum(),
    name="infinite_count"
)

print(infinite_counts[infinite_counts > 0]
      if infinite_counts.any()
      else "No infinite values found.")

# 5. Check negative values in numeric columns
print("\n5. Negative Values:")
negative_counts = (numeric_df < 0).sum()

print(negative_counts[negative_counts > 0]
      if negative_counts.any()
      else "No negative values found.")

# 6. Check zero values in important columns
print("\n6. Zero Values in Important Metrics:")

important_columns = [
    "num_requests",
    "duration_s",
    "request_throughput",
    "mean_ttft_ms",
    "mean_tpot_ms",
    "mean_itl_ms",
    "mean_e2el_ms"
]

for column in important_columns:
    if column in df.columns:
        print(f"{column}: {(df[column] == 0).sum()}")

# 7. Check unique categorical values
print("\n7. Categorical Column Values:")

categorical_columns = [
    "model",
    "model_family",
    "hardware",
    "engine",
    "profile"
]

for column in categorical_columns:
    if column in df.columns:
        print(f"\n{column}:")
        print(df[column].value_counts())

# 8. Check statistical outliers using IQR
print("\n8. Potential Outliers (IQR Method):")

latency_columns = [
    "mean_ttft_ms",
    "mean_tpot_ms",
    "mean_itl_ms",
    "mean_e2el_ms"
]

for column in latency_columns:

    if column not in df.columns:
        continue

    q1 = df[column].quantile(0.25)
    q3 = df[column].quantile(0.75)

    iqr = q3 - q1

    lower_limit = q1 - 1.5 * iqr
    upper_limit = q3 + 1.5 * iqr

    outliers = df[
        (df[column] < lower_limit) |
        (df[column] > upper_limit)
    ]

    print(f"\n{column}")
    print("Lower limit:", lower_limit)
    print("Upper limit:", upper_limit)
    print("Potential outliers:", len(outliers))

print("\n========== ANALYSIS COMPLETED ==========")
