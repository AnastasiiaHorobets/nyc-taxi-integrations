from pathlib import Path
from urllib.parse import quote

import requests

from src.config import GRAPH_API_URL, ONEDRIVE_FOLDER


def get_drive_info(access_token: str) -> dict:
    response = requests.get(
        f"{GRAPH_API_URL}/me/drive",
        headers={
            "Authorization": f"Bearer {access_token}",
        },
        timeout=30,
    )

    response.raise_for_status()

    return response.json()


def upload_file(file_path: Path, access_token: str) -> dict:
    remote_path = quote(f"{ONEDRIVE_FOLDER}/{file_path.name}")
    url = f"{GRAPH_API_URL}/me/drive/root:/{remote_path}:/content"

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    with file_path.open("rb") as file:
        response = requests.put(
            url,
            headers=headers,
            data=file,
            timeout=60,
        )

    response.raise_for_status()

    return response.json()