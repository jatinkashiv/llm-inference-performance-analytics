
import sys
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))


PROCESSED_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "cleaned_benchmarks.parquet"
)

OUTPUT_DIR = PROJECT_ROOT / "visualizations"


def load_processed_data():

    if not PROCESSED_FILE.exists():
        raise FileNotFoundError(
            "Processed dataset not found. "
            "Run 03_data_cleaning.py first."
        )

    return pd.read_parquet(PROCESSED_FILE)


def setup_visualization():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    sns.set_theme(style="whitegrid")


# 1. Model latency comparison
def plot_model_latency(df):

    result = (
        df.groupby("model")["mean_e2el_ms"]
        .mean()
        .sort_values()
    )

    plt.figure(figsize=(12, 6))

    sns.barplot(
        x=result.values,
        y=result.index
    )

    plt.title("Average End-to-End Latency by Model")
    plt.xlabel("Latency (ms)")
    plt.ylabel("Model")

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "model_latency_comparison.png",
        dpi=300
    )

    plt.close()


# 2. Engine throughput comparison
def plot_engine_throughput(df):

    result = (
        df.groupby("engine")["request_throughput"]
        .mean()
        .sort_values(ascending=False)
    )

    plt.figure(figsize=(10, 6))

    sns.barplot(
        x=result.index,
        y=result.values
    )

    plt.title("Average Request Throughput by Engine")
    plt.xlabel("Inference Engine")
    plt.ylabel("Requests per Second")

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "engine_throughput_comparison.png",
        dpi=300
    )

    plt.close()


# 3. Concurrency vs latency
def plot_concurrency_latency(df):

    result = (
        df.groupby("concurrency")["mean_e2el_ms"]
        .mean()
        .reset_index()
        .sort_values("concurrency")
    )

    plt.figure(figsize=(10, 6))

    sns.lineplot(
        data=result,
        x="concurrency",
        y="mean_e2el_ms",
        marker="o"
    )

    plt.title("Concurrency vs Average End-to-End Latency")
    plt.xlabel("Concurrency")
    plt.ylabel("Latency (ms)")

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "concurrency_vs_latency.png",
        dpi=300
    )

    plt.close()


# 4. Performance correlation heatmap
def plot_performance_heatmap(df):

    metrics = [
        "request_throughput",
        "total_token_throughput",
        "mean_ttft_ms",
        "mean_tpot_ms",
        "mean_itl_ms",
        "mean_e2el_ms"
    ]

    correlation = df[metrics].corr()

    plt.figure(figsize=(10, 7))

    sns.heatmap(
        correlation,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0
    )

    plt.title("Performance Metrics Correlation")

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "performance_correlation_heatmap.png",
        dpi=300
    )

    plt.close()


if __name__ == "__main__":

    print("Loading processed benchmark data...")

    df = load_processed_data()

    setup_visualization()

    print("\nGenerating visualizations...")

    plot_model_latency(df)
    print("Model latency chart generated.")

    plot_engine_throughput(df)
    print("Engine throughput chart generated.")

    plot_concurrency_latency(df)
    print("Concurrency latency chart generated.")

    plot_performance_heatmap(df)
    print("Performance heatmap generated.")

    print("\nAll visualizations saved successfully!")
    print("Output directory:", OUTPUT_DIR)
