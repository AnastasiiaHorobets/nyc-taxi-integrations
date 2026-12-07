import os
from pathlib import Path

import dropbox
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")


def get_dropbox_client() -> dropbox.Dropbox:
    return dropbox.Dropbox(
        oauth2_refresh_token=os.environ["DROPBOX_REFRESH_TOKEN"],
        app_key=os.environ["DROPBOX_APP_KEY"],
        app_secret=os.environ["DROPBOX_APP_SECRET"],
    )


def upload_file(file_path: Path):
    client = get_dropbox_client()

    folder = os.environ["DROPBOX_FOLDER"].rstrip("/")
    destination = f"{folder}/{file_path.name}"

    with file_path.open("rb") as file:
        result = client.files_upload(
            file.read(),
            destination,
            mode=dropbox.files.WriteMode.overwrite,
        )

    return result