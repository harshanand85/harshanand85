"""Read-only Zerodha Kite Connect adapter. No order APIs are exposed."""
import os
from pathlib import Path

from dotenv import load_dotenv
from kiteconnect import KiteConnect

# Prefer the workspace .env values so an older Codespaces secret cannot
# silently override the freshly generated daily access token.
load_dotenv(Path(".env"), override=True)


class KiteReadOnlyClient:
    def __init__(self):
        api_key = os.getenv("KITE_API_KEY", "").strip()
        access_token = os.getenv("KITE_ACCESS_TOKEN", "").strip()
        if not api_key or not access_token:
            raise RuntimeError(
                "Set KITE_API_KEY and today's KITE_ACCESS_TOKEN in the root .env file."
            )
        self.client = KiteConnect(api_key=api_key)
        self.client.set_access_token(access_token)

    def verify(self):
        """Validate the current session without placing or modifying orders."""
        return self.client.profile()

    def instruments(self, exchange="NSE"):
        return self.client.instruments(exchange)

    def quote(self, instruments):
        return self.client.quote(instruments)

    def historical_data(self, instrument_token, from_date, to_date, interval="5minute"):
        return self.client.historical_data(instrument_token, from_date, to_date, interval)
