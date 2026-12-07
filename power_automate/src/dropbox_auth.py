
import os
from pathlib import Path

from dotenv import load_dotenv, set_key
from dropbox import DropboxOAuth2FlowNoRedirect


def main():
    env_path = Path(__file__).resolve().parents[1] / ".env"
    load_dotenv(env_path)

    auth_flow = DropboxOAuth2FlowNoRedirect(
        consumer_key=os.environ["DROPBOX_APP_KEY"],
        consumer_secret=os.environ["DROPBOX_APP_SECRET"],
        token_access_type="offline",
    )

    authorize_url = auth_flow.start()

    print("Open this URL in your browser:")
    print(authorize_url)

    auth_code = input("Enter authorization code: ").strip()
    result = auth_flow.finish(auth_code)

    set_key(
        str(env_path),
        "DROPBOX_REFRESH_TOKEN",
        result.refresh_token,
    )

    print("Dropbox authentication successful.")
    print("Refresh token saved to .env.")


if __name__ == "__main__":
    main()