
import sys
from pathlib import Path
import numpy as np
import pandas as pd

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.services.data_loader import load_benchmark_data


# File paths
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_FILE = PROCESSED_DIR / "cleaned_benchmarks.parquet"


def clean_benchmark_data(df: pd.DataFrame) -> pd.DataFrame:

    print("\n========== DATA CLEANING STARTED ==========")

    original_rows = len(df)

    # Work on a copy. Never modify the original DataFrame.
    cleaned_df = df.copy()

    # 1. Remove exact duplicate records
    duplicates = cleaned_df.duplicated().sum()
    cleaned_df = cleaned_df.drop_duplicates()

    print(f"\nDuplicate rows removed: {duplicates}")

    # 2. Replace infinite numerical values with NaN
    numeric_columns = cleaned_df.select_dtypes(
        include=np.number
    ).columns

    infinite_count = np.isinf(
        cleaned_df[numeric_columns]
    ).sum().sum()

    cleaned_df[numeric_columns] = cleaned_df[
        numeric_columns
    ].replace([np.inf, -np.inf], np.nan)

    print(f"Infinite values replaced: {infinite_count}")

    # 3. Remove records missing critical identifiers
    critical_columns = [
        "run_id",
        "model",
        "hardware",
        "engine"
    ]

    missing_critical = cleaned_df[
        critical_columns
    ].isna().any(axis=1).sum()

    cleaned_df = cleaned_df.dropna(
        subset=critical_columns
    )

    print(f"Rows missing critical identifiers removed: {missing_critical}")

    # 4. Validate essential numerical fields
    non_negative_columns = [
        "tensor_parallelism",
        "concurrency",
        "num_requests",
        "duration_s",
        "request_throughput",
        "input_token_throughput",
        "output_token_throughput",
        "total_token_throughput",
        "mean_ttft_ms",
        "median_ttft_ms",
        "p90_ttft_ms",
        "p99_ttft_ms",
        "mean_tpot_ms",
        "median_tpot_ms",
        "p90_tpot_ms",
        "p99_tpot_ms",
        "mean_itl_ms",
        "median_itl_ms",
        "p90_itl_ms",
        "p99_itl_ms",
        "mean_e2el_ms",
        "median_e2el_ms",
        "p90_e2el_ms",
        "p99_e2el_ms"
    ]

    # Negative values are invalid for these metrics.
    invalid_mask = (
        cleaned_df[non_negative_columns].lt(0).any(axis=1)
    )

    invalid_rows = invalid_mask.sum()

    cleaned_df = cleaned_df.loc[~invalid_mask].copy()

    print(f"Rows with negative metrics removed: {invalid_rows}")

    # 5. Remove records with missing essential performance metrics
    required_metrics = [
        "num_requests",
        "duration_s",
        "request_throughput",
        "mean_ttft_ms",
        "mean_tpot_ms",
        "mean_e2el_ms"
    ]

    missing_metrics = cleaned_df[
        required_metrics
    ].isna().any(axis=1).sum()

    cleaned_df = cleaned_df.dropna(
        subset=required_metrics
    )

    print(f"Rows missing essential metrics removed: {missing_metrics}")

    # 6. Validate positive request count and duration
    invalid_execution = (
        (cleaned_df["num_requests"] <= 0) |
        (cleaned_df["duration_s"] <= 0)
    )

    invalid_execution_count = invalid_execution.sum()

    cleaned_df = cleaned_df.loc[
        ~invalid_execution
    ].copy()

    print(f"Invalid execution records removed: {invalid_execution_count}")

    # 7. Reset index
    cleaned_df = cleaned_df.reset_index(drop=True)

    print("\n========== CLEANING SUMMARY ==========")

    print("Original rows:", original_rows)
    print("Final rows:", len(cleaned_df))
    print("Rows removed:", original_rows - len(cleaned_df))
    print("Final columns:", len(cleaned_df.columns))

    print("\nRemaining missing values:")
    print(cleaned_df.isnull().sum().sum())

    return cleaned_df


if __name__ == "__main__":

    # Load raw data
    df = load_benchmark_data()

    # Clean data
    cleaned_df = clean_benchmark_data(df)

    # Save processed data
    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    cleaned_df.to_parquet(
        OUTPUT_FILE,
        index=False
    )

    print("\nProcessed dataset saved successfully!")
    print("Location:", OUTPUT_FILE)
