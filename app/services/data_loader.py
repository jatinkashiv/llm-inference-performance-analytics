from pathlib import Path

import pandas as pd
from datasets import load_dataset

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATASET_ID = "agent-perf-bench/AgentPerfBench"
DATASET_CONFIG = "trace_replay"
DATASET_SPLIT = "summary"

RAW_DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "trace_replay_summary.parquet"
)


def load_benchmark_data() -> pd.DataFrame:

    RAW_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Load locally if dataset already exists
    if RAW_DATA_PATH.exists():

        print("Loading dataset from local storage...")

        df = pd.read_parquet(RAW_DATA_PATH)

    else:

        print("Local dataset not found.")
        print("Downloading AgentPerfBench from Hugging Face...")

        dataset = load_dataset(
            DATASET_ID,
            DATASET_CONFIG,
            split=DATASET_SPLIT
        )

        df = dataset.to_pandas()

        # Save original dataset locally
        df.to_parquet(
            RAW_DATA_PATH,
            index=False
        )

        print("Dataset downloaded and saved locally!")

    print("Dataset loaded successfully!")
    print("Shape:", df.shape)

    return df
