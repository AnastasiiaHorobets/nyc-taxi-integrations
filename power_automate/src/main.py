import argparse
from datetime import date

from src.data_loader import load_data
from src.dropbox_client import upload_file
from src.report_generator import generate_report


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate and upload NYC Taxi Gold data report"
    )

    parser.add_argument(
        "--date-from",
        type=date.fromisoformat,
        required=True,
    )

    parser.add_argument(
        "--date-to",
        type=date.fromisoformat,
        required=True,
        help="End date (exclusive)",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_arguments()

    df = load_data(args.date_from, args.date_to)
    print(f"Total rows: {len(df)}")

    report_path = generate_report(
        df,
        args.date_from,
        args.date_to,
    )
    print(f"Report generated: {report_path.name}")

    result = upload_file(report_path)

    print(f"Uploaded to Dropbox: {result.name}")
    print(f"File size: {result.size} bytes")


if __name__ == "__main__":
    main()