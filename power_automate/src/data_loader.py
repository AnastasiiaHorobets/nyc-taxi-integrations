from datetime import date

import pandas as pd

from src.config import DATA_PATH


def load_data(date_from: date, date_to: date) -> pd.DataFrame:
    if date_from >= date_to:
        raise ValueError("Invalid reporting period")

    df = pd.read_parquet(
        DATA_PATH,
        filters=[
            ("trip_date", ">=", date_from),
            ("trip_date", "<", date_to),
        ],
    )

    if df.empty:
        raise ValueError("No data found for the selected period")

    return df.sort_values(
        ["trip_date", "pickup_location_id"]
    ).reset_index(drop=True)