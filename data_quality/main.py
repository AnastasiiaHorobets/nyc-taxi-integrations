import os

from dotenv import load_dotenv

from telegram_bot import create_application


def get_bot_token() -> str:
    load_dotenv()

    token = os.getenv("TELEGRAM_BOT_TOKEN")

    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN is not configured")

    return token


def main() -> None:
    token = get_bot_token()
    app = create_application(token)

    print("NYC Taxi Data Quality Bot is running...")

    app.run_polling()


if __name__ == "__main__":
    main()
