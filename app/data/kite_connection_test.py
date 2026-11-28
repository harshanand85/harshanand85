"""Verify authenticated, read-only Kite connectivity."""
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(".env"), override=True)

from app.data.kite_client import KiteReadOnlyClient


def main():
    kite = KiteReadOnlyClient()
    profile = kite.verify()
    print("Authenticated as:", profile.get("user_name", "Kite user"))
    instruments = kite.instruments("NSE")
    print("NSE instruments downloaded:", len(instruments))
    print("Read-only connectivity: OK")


if __name__ == "__main__":
    main()
