"""Create a daily Kite access token locally; never send credentials to ChatGPT."""
import os
from pathlib import Path
from kiteconnect import KiteConnect
from dotenv import load_dotenv, set_key

ENV_PATH = Path(__file__).resolve().parents[2] / ".env"

def main():
    # IMPORTANT: use the credentials in this project's .env, not stale
    # Codespaces environment variables from an older Kite app.
    load_dotenv(ENV_PATH, override=True)
    api_key = os.getenv("KITE_API_KEY", "").strip()
    api_secret = os.getenv("KITE_API_SECRET", "").strip()
    if not api_key or not api_secret:
        raise SystemExit(
            "Add the API key and API secret for the SAME active Kite Connect app "
            "to the project-root .env file, then run this login again."
        )
    kite = KiteConnect(api_key=api_key)
    print("\n1) Open this URL and sign in to Zerodha:\n")
    print(kite.login_url())
    print("\n2) After login, copy request_token from the redirected URL.")
    request_token = input("Paste request_token here (input stays in this terminal): ").strip()
    if not request_token:
        raise SystemExit("No request_token supplied.")
    session = kite.generate_session(request_token, api_secret=api_secret)
    access_token = session["access_token"]
    set_key(str(ENV_PATH), "KITE_ACCESS_TOKEN", access_token)
    print("Kite session saved to the project .env. Do not commit or share this file.")
    print("Session user:", session.get("user_name", "authenticated"))

if __name__ == "__main__":
    main()
