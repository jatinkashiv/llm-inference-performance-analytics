from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_FILE = (PROJECT_ROOT/ "data"/ "processed"/ "cleaned_benchmarks.parquet")

def load_processed_data() -> pd.DataFrame:
    """Load the cleaned benchmark dataset."""

    if not PROCESSED_FILE.exists():
        raise FileNotFoundError(
            "Cleaned dataset not found. "
            "Run notebooks/03_data_cleaning.py first."
        )

    return pd.read_parquet(PROCESSED_FILE)


def get_dataset_summary(df: pd.DataFrame) -> dict:
    """Return basic dataset information."""

    return {
        "total_records": len(df),
        "total_models": int(df["model"].nunique()),
        "total_engines": int(df["engine"].nunique()),
        "total_hardware_configs": int(df["hardware"].nunique()),
        "available_columns": df.columns.tolist()
    }


def analyze_model_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Compare average performance across models."""

    return (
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
        .reset_index()
    )


def analyze_engine_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Compare inference engines."""

    return (
        df.groupby("engine")
        .agg(
            total_runs=("run_id", "count"),
            avg_latency_ms=("mean_e2el_ms", "mean"),
            avg_ttft_ms=("mean_ttft_ms", "mean"),
            avg_tpot_ms=("mean_tpot_ms", "mean"),
            avg_throughput=("request_throughput", "mean")
        )
        .round(2)
        .reset_index()
    )


def analyze_concurrency_impact(df: pd.DataFrame) -> pd.DataFrame:
    """Analyse how concurrency relates to performance."""

    return (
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
        .reset_index()
    )


def analyze_hardware_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Compare hardware configurations."""

    return (
        df.groupby("hardware")
        .agg(
            total_runs=("run_id", "count"),
            avg_latency_ms=("mean_e2el_ms", "mean"),
            avg_throughput=("request_throughput", "mean"),
            avg_token_throughput=("total_token_throughput", "mean")
        )
        .round(2)
        .reset_index()
    )


def get_top_throughput_configurations(
    df: pd.DataFrame,
    limit: int = 10
) -> pd.DataFrame:
    """Return configurations with the highest token throughput."""

    if limit < 1:
        raise ValueError("Limit must be greater than zero.")

    return (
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
        .head(limit)
        .round(2)
        .reset_index()
    )
