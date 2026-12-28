import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.services.analytics import (
    load_processed_data,
    get_dataset_summary,
    analyze_model_performance,
    analyze_engine_performance,
    analyze_concurrency_impact,
    analyze_hardware_performance,
    get_top_throughput_configurations
)


if __name__ == "__main__":

    df = load_processed_data()

    print("\n========== DATASET SUMMARY ==========")
    print(get_dataset_summary(df))

    print("\n========== MODEL PERFORMANCE ==========")
    print(analyze_model_performance(df))

    print("\n========== ENGINE PERFORMANCE ==========")
    print(analyze_engine_performance(df))

    print("\n========== CONCURRENCY IMPACT ==========")
    print(analyze_concurrency_impact(df))

    print("\n========== HARDWARE PERFORMANCE ==========")
    print(analyze_hardware_performance(df))

    print("\n========== TOP THROUGHPUT CONFIGURATIONS ==========")
    print(get_top_throughput_configurations(df, limit=10))

    print("\nAnalytics service testing completed!")
