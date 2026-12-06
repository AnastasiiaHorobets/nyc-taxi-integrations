import asyncio
from io import BytesIO

from telegram import Message, Update
from telegram.ext import Application, CommandHandler, ContextTypes

from data_loader import get_available_periods
from report_generator import generate_period_report, generate_report
from validation_runner import run_period_validation, run_validation


async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    await update.message.reply_text(
        "Welcome to NYC Taxi Data Quality Bot!\n\nUse /help to see available commands."
    )


async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    await update.message.reply_text(
        "Available commands:\n\n"
        "/start - Start the bot\n"
        "/help - Show instructions\n"
        "/periods - Show available periods\n"
        "/validate bronze 2025-01 - Validate one month\n"
        "/validate bronze all - Validate all months\n\n"
        "Supported layers: bronze, silver"
    )


async def periods_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    bronze = get_available_periods("bronze")
    silver = get_available_periods("silver")

    await update.message.reply_text(
        "Available periods\n\n"
        f"Bronze ({len(bronze)} months):\n"
        f"{', '.join(bronze)}\n\n"
        f"Silver ({len(silver)} months):\n"
        f"{', '.join(silver)}"
    )


def build_validation_report(layer: str, period: str) -> str:
    if period == "all":
        results = run_period_validation(layer)
        return generate_period_report(results, layer)

    result = run_validation(layer, period)
    return generate_report(result, layer, period)


async def send_report(
    message: Message,
    report: str,
    layer: str,
    period: str,
) -> None:
    if len(report) <= 4096:
        await message.reply_text(report)
        return

    document = BytesIO(report.encode("utf-8"))

    await message.reply_document(
        document=document,
        filename=f"data_quality_{layer}_{period}.txt",
        caption="Data Quality Report",
    )


async def validate_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    message = update.effective_message

    if message is None:
        return

    if len(context.args or []) != 2:
        await message.reply_text(
            "Usage: /validate <layer> <period>\n"
            "Example: /validate bronze 2025-01\n"
            "Example: /validate silver all"
        )
        return

    layer, period = context.args

    layer = layer.lower()
    period = period.lower()

    await message.reply_text(f"Validation started: {layer} / {period}")

    try:
        report = await asyncio.to_thread(
            build_validation_report,
            layer,
            period,
        )

        await send_report(message, report, layer, period)

    except (ValueError, FileNotFoundError) as error:
        await message.reply_text(str(error))

    except Exception:
        await message.reply_text("Validation failed. Check application logs.")
        raise


def create_application(token: str) -> Application:
    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("periods", periods_command))
    app.add_handler(CommandHandler("validate", validate_command))

    return app
