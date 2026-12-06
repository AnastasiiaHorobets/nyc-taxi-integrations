# NYC Taxi — Data Quality

A Telegram bot that checks the quality of New York City Yellow Taxi trip data. It reads local Parquet files, runs Great Expectations checks, and sends a report for one month or all available months in a selected data layer.

## Getting started

You need Python 3.11 or later, [uv](https://docs.astral.sh/uv/), a Telegram bot token from [@BotFather](https://t.me/BotFather), and at least one Parquet file.

From the repository root, install the dependencies:

```bash
cd data_quality
uv sync --locked
```

Create a `.env` file in `data_quality/` with your bot token:

```dotenv
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
```

Place the Parquet files at the paths below, then start the bot from `data_quality/`:

```bash
uv run main.py
```

Open the bot in Telegram and send `/periods` to see which months are available.

## Input data

Paths are relative to the repository root. Replace `YYYY-MM` with the trip month, for example `2025-01`.

| Layer | File path | Contents |
| --- | --- | --- |
| Bronze | `data/raw/yellow_tripdata_YYYY-MM.parquet` | Raw Yellow Taxi trip records |
| Silver | `data/processed/silver_yellow_taxi_YYYY-MM.parquet` | Processed trip records with standardized column names |

Prepare Silver files separately. The repository's `.gitignore` excludes the local data directory and `.env` files.

## Telegram commands

| Command | Action |
| --- | --- |
| `/start` | Show the welcome message |
| `/help` | List available commands |
| `/periods` | List available months for Bronze and Silver |
| `/validate bronze 2025-01` | Check Bronze data for January 2025 |
| `/validate silver all` | Check every available month of Silver data |

Both layers support single-month and all-month validation. Reports longer than 4,096 characters are sent as `.txt` attachments.

## Quality checks

- **Schema and completeness.** Require pickup and drop-off timestamps, pickup location ID, trip distance, fare amount, and total amount. Check these columns for null values.
- **Consistency.** Require drop-off to occur after pickup.
- **Validity.** Require trip distance and fare amount to be greater than zero.
- **Distribution.** Check the mean and median of trip distance and fare amount against configured ranges.

Each report includes the overall status, counts of passed and failed checks, and details of failed checks. All-month reports also include a breakdown by month.

## Project structure

All Python modules are in `data_quality/`.

| File | Purpose |
| --- | --- |
| `main.py` | Load the bot token and start Telegram polling |
| `telegram_bot.py` | Handle commands and send reports |
| `config.py` | Define input directories and filename patterns |
| `data_loader.py` | Discover available months and load Parquet files |
| `expectations.py` | Define data quality rules for each layer |
| `validation_runner.py` | Run Great Expectations validations |
| `report_generator.py` | Format single-month and all-month reports |
