import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = BASE_DIR.parent

DATA_PATH = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "fact_taxi_daily_2025.parquet"
)

REPORTS_DIR = BASE_DIR / "reports"

load_dotenv(BASE_DIR / ".env")

CLIENT_ID = os.getenv("CLIENT_ID")
TENANT_ID = os.getenv("TENANT_ID")

SCOPES = ["Files.ReadWrite"]

GRAPH_API_URL = "https://graph.microsoft.com/v1.0"

ONEDRIVE_FOLDER = "nyc-taxi-reports"