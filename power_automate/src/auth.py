import msal

from src.config import CLIENT_ID, SCOPES


def create_client() -> msal.PublicClientApplication:
    if not CLIENT_ID:
        raise ValueError("Missing Microsoft Client ID")

    return msal.PublicClientApplication(
        client_id=CLIENT_ID,
        authority="https://login.microsoftonline.com/consumers",
    )


def acquire_token(client: msal.PublicClientApplication) -> str:
    result = client.acquire_token_interactive(scopes=SCOPES)

    if "access_token" not in result:
        raise RuntimeError(
            result.get("error_description", "Authentication failed")
        )

    return result["access_token"]


def get_access_token() -> str:
    client = create_client()

    return acquire_token(client)