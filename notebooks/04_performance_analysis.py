
import sys
from pathlib import Path

import pandas as pd

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))


# Processed dataset location
PROCESSED_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "cleaned_benchmarks.parquet"
)


def load_processed_data():

    if not PROCESSED_FILE.exists():
        raise FileNotFoundError(
            "Cleaned dataset not found. "
            "Run 03_data_cleaning.py first."
        )

    return pd.read_parquet(PROCESSED_FILE)


def analyze_model_performance(df):

    print("\n========== MODEL PERFORMANCE ==========")

    result = (
        df.groupby("model")
        .agg(
            total_runs=("run_id", "count"),
            avg_latency_ms=("mean_e2el_ms", "mean"),
            avg_ttft_ms=("mean_ttft_ms", "mean"),
            avg_tpot_ms=("mean_tpot_ms", "mean"),
            avg_throughput=("request_throughput", "mean")
        )
        .sort_values("avg_latency_ms")
        .round(2)
    )

    print(result)

    return result


def analyze_engine_performance(df):

    print("\n========== ENGINE PERFORMANCE ==========")

    result = (
        df.groupby("engine")
        .agg(
            total_runs=("run_id", "count"),
            avg_latency_ms=("mean_e2el_ms", "mean"),
            avg_ttft_ms=("mean_ttft_ms", "mean"),
            avg_tpot_ms=("mean_tpot_ms", "mean"),
            avg_throughput=("request_throughput", "mean")
        )
        .round(2)
    )

    print(result)

    return result


def analyze_concurrency_impact(df):

    print("\n========== CONCURRENCY IMPACT ==========")

    result = (
        df.groupby("concurrency")
        .agg(
            total_runs=("run_id", "count"),
            avg_latency_ms=("mean_e2el_ms", "mean"),
            avg_ttft_ms=("mean_ttft_ms", "mean"),
            avg_throughput=("request_throughput", "mean"),
            avg_token_throughput=("total_token_throughput", "mean")
        )
        .sort_index()
        .round(2)
    )

    print(result)

    return result


def analyze_hardware_performance(df):

    print("\n========== HARDWARE PERFORMANCE ==========")

    result = (
        df.groupby("hardware")
        .agg(
            total_runs=("run_id", "count"),
            avg_latency_ms=("mean_e2el_ms", "mean"),
            avg_throughput=("request_throughput", "mean"),
            avg_token_throughput=("total_token_throughput", "mean")
        )
        .round(2)
    )

    print(result)

    return result


def analyze_top_throughput(df):

    print("\n========== TOP THROUGHPUT CONFIGURATIONS ==========")

    result = (
        df.groupby(
            ["model", "hardware", "engine", "concurrency"]
        )
        .agg(
            avg_request_throughput=("request_throughput", "mean"),
            avg_token_throughput=("total_token_throughput", "mean"),
            avg_latency_ms=("mean_e2el_ms", "mean"),
            total_runs=("run_id", "count")
        )
        .sort_values(
            "avg_token_throughput",
            ascending=False
        )
        .head(10)
        .round(2)
    )

    print(result)

    return result


if __name__ == "__main__":

    df = load_processed_data()

    print("Loaded processed dataset:", df.shape)

    analyze_model_performance(df)

    analyze_engine_performance(df)

    analyze_concurrency_impact(df)

    analyze_hardware_performance(df)

    analyze_top_throughput(df)

    print("\n========== PERFORMANCE ANALYSIS COMPLETED ==========")
