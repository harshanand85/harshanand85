"""Read-only Zerodha Kite Connect adapter. No order APIs are exposed."""
import os
from kiteconnect import KiteConnect

class KiteReadOnlyClient:
    def __init__(self):
        api_key = os.getenv("KITE_API_KEY")
        access_token = os.getenv("KITE_ACCESS_TOKEN")
        if not api_key or not access_token:
            raise RuntimeError("Set KITE_API_KEY and KITE_ACCESS_TOKEN in your local .env")
        self.client = KiteConnect(api_key=api_key)
        self.client.set_access_token(access_token)

    def instruments(self, exchange="NSE"):
        return self.client.instruments(exchange)

    def historical_data(self, instrument_token, from_date, to_date, interval="5minute"):
        return self.client.historical_data(instrument_token, from_date, to_date, interval)
