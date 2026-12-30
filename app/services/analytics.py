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


def compare_engines(
    df: pd.DataFrame,
    engine_a: str,
    engine_b: str
) -> dict:
    """
    Compare two inference engines under identical
    model, hardware, profile, concurrency and
    tensor-parallelism conditions.
    """

    if engine_a == engine_b:
        raise ValueError("Select two different engines.")

    available_engines = set(df["engine"].dropna().unique())

    if engine_a not in available_engines:
        raise ValueError(f"Engine not found: {engine_a}")

    if engine_b not in available_engines:
        raise ValueError(f"Engine not found: {engine_b}")

    matching_columns = [
        "model",
        "hardware",
        "profile",
        "concurrency",
        "tensor_parallelism"
    ]

    metrics = [
        "mean_e2el_ms",
        "mean_ttft_ms",
        "mean_tpot_ms",
        "request_throughput",
        "total_token_throughput"
    ]

    # Keep only the two selected engines
    selected = df[
        df["engine"].isin([engine_a, engine_b])
    ].copy()

    # Average repeated runs under the same conditions
    grouped = (
        selected.groupby(
            matching_columns + ["engine"],
            as_index=False
        )[metrics]
        .mean()
    )

    # Create side-by-side engine columns
    pivoted = grouped.pivot(
        index=matching_columns,
        columns="engine",
        values=metrics
    )

    # Keep only conditions tested by both engines
    pivoted = pivoted.dropna(
        subset=[
            (metric, engine_a) for metric in metrics
        ] + [
            (metric, engine_b) for metric in metrics
        ]
    )

    if pivoted.empty:
        return {
            "engine_a": engine_a,
            "engine_b": engine_b,
            "matched_configurations": 0,
            "message": "No matching benchmark configurations found.",
            "comparisons": []
        }

    pivoted.columns = [
        f"{metric}_{engine}"
        for metric, engine in pivoted.columns
    ]

    result = pivoted.reset_index()

    # Difference is engine_b minus engine_a.
    # Negative latency difference means engine_b is faster.
    result["latency_difference_ms"] = (
        result[f"mean_e2el_ms_{engine_b}"]
        - result[f"mean_e2el_ms_{engine_a}"]
    )

    result["latency_change_percent"] = (
        result["latency_difference_ms"]
        / result[f"mean_e2el_ms_{engine_a}"].replace(0, float("nan"))
    ) * 100

    # Positive throughput difference means engine_b
    # has higher throughput.
    result["throughput_difference"] = (
        result[f"request_throughput_{engine_b}"]
        - result[f"request_throughput_{engine_a}"]
    )

    result["throughput_change_percent"] = (
        result["throughput_difference"]
        / result[f"request_throughput_{engine_a}"].replace(0, float("nan"))
    ) * 100

    result = result.round(2)

    safe_result = result.astype(object).where(
    pd.notna(result),
    None
    )

    return {
    "engine_a": engine_a,
    "engine_b": engine_b,
    "matched_configurations": len(safe_result),
    "comparison_rule": (
        "Matched by model, hardware, profile, "
        "concurrency and tensor_parallelism."
    ),
    "difference_rule": (
        "Differences are engine_b minus engine_a. "
        "Negative latency is better for engine_b; "
        "positive throughput is better for engine_b."
    ),
    "comparisons": safe_result.to_dict(orient="records")
    }


def analyze_latency_percentiles(df: pd.DataFrame) -> pd.DataFrame:
    """
    Analyse average run-level p50, p90 and p99
    end-to-end latency for each model and engine.
    """

    return (
        df.groupby(["model", "engine"])
        .agg(
            total_runs=("run_id", "count"),
            avg_p50_latency_ms=("median_e2el_ms", "mean"),
            avg_p90_latency_ms=("p90_e2el_ms", "mean"),
            avg_p99_latency_ms=("p99_e2el_ms", "mean")
        )
        .round(2)
        .reset_index()
        .sort_values(
            ["model", "engine"]
        )
    )
