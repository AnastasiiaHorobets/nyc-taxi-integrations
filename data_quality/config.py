from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data"

BRONZE_DIR = DATA_DIR / "raw"
SILVER_DIR = DATA_DIR / "processed"

REPORTS_DIR = Path(__file__).resolve().parent / "reports"

DEFAULT_PERIOD = "2025-01"

DATASET_CONFIG = {
    "bronze": {
        "directory": BRONZE_DIR,
        "filename": "yellow_tripdata_{period}.parquet",
    },
    "silver": {
        "directory": SILVER_DIR,
        "filename": "silver_yellow_taxi_{period}.parquet",
    },
}
