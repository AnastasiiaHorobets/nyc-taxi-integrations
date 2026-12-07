import json
from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd

from src.config import REPORTS_DIR

def create_metadata(date_from: date, date_to: date, total_rows: int) -> dict:
    return {
        "source": "NYC Taxi Gold Warehouse",
        "date_from": date_from.isoformat(),
        "date_to_exclusive": date_to.isoformat(),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_rows": total_rows,
    }

def serialize_data(df: pd.DataFrame) -> list[dict]:
    return json.loads(
        df.to_json(
            orient="records",
            date_format="iso",
        )
    )

def build_report(
    df: pd.DataFrame,
    date_from: date,
    date_to: date,
) -> dict:
    return {
        "metadata": create_metadata(
            date_from,
            date_to,
            len(df),
        ),
        "data": serialize_data(df),
    }

def save_report(report: dict, file_path: Path) -> Path:
    file_path.parent.mkdir(parents=True, exist_ok=True)

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, allow_nan=False)

    return file_path

def generate_report( df: pd.DataFrame, date_from: date, date_to: date, ) -> Path:
    report = build_report(df, date_from, date_to)

    file_path = REPORTS_DIR / (
        f"taxi_report_{date_from}_{date_to}.json"
    )

    return save_report(report, file_path)