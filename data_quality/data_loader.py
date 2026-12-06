from datetime import datetime
from pathlib import Path

import pandas as pd

from config import DATASET_CONFIG, DEFAULT_PERIOD


def get_layer_config(layer: str) -> dict:
    if layer not in DATASET_CONFIG:
        raise ValueError(f"Unsupported data layer: {layer}")

    return DATASET_CONFIG[layer]


def validate_period(period: str) -> None:
    try:
        parsed_period = datetime.strptime(period, "%Y-%m")

        if parsed_period.strftime("%Y-%m") != period:
            raise ValueError

    except ValueError:
        raise ValueError("Expected period format: YYYY-MM") from None


def get_dataset_path(layer: str, period: str) -> Path:
    config = get_layer_config(layer)
    validate_period(period)

    path = config["directory"] / config["filename"].format(period=period)

    if not path.is_file():
        raise FileNotFoundError(f"Dataset not found: {path}")

    return path


def load_dataset(
    layer: str,
    period: str = DEFAULT_PERIOD,
    columns: list[str] | None = None,
) -> pd.DataFrame:
    path = get_dataset_path(layer, period)

    return pd.read_parquet(path, columns=columns)


def get_available_periods(layer: str) -> list[str]:
    config = get_layer_config(layer)
    prefix = config["filename"].split("{period}")[0]

    periods = []

    for path in config["directory"].glob(f"{prefix}*.parquet"):
        if not path.is_file():
            continue

        period = path.stem.removeprefix(prefix)

        try:
            validate_period(period)
        except ValueError:
            continue

        periods.append(period)

    return sorted(periods)
