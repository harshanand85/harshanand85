"""Live Nifty 50 read-only market monitor for Zerodha Kite Connect.

Fetches 5-minute candles for the configured Nifty 50 constituents and refreshes
live quotes. It never places, modifies, or cancels orders.
"""
import os
import time
from datetime import datetime, timedelta
from dotenv import load_dotenv
import pandas as pd

from app.data.kite_client import KiteReadOnlyClient
from app.indicators import add_indicators
from app.signals import generate_signal
from app.risk import position_size

# Review this list against the official NSE Nifty 50 factsheet when constituents
# change. It is deliberately explicit so the scan never silently includes all NSE stocks.
NIFTY50 = [
    "ADANIENT", "ADANIPORTS", "APOLLOHOSP", "ASIANPAINT", "AXISBANK",
    "BAJAJ-AUTO", "BAJFINANCE", "BAJAJFINSV", "BEL", "BHARTIARTL",
    "CIPLA", "COALINDIA", "DRREDDY", "EICHERMOT", "ETERNAL",
    "GRASIM", "HCLTECH", "HDFCBANK", "HDFCLIFE", "HEROMOTOCO",
    "HINDALCO", "HINDUNILVR", "ICICIBANK", "INDUSINDBK", "INFY",
    "ITC", "JIOFIN", "JSWSTEEL", "KOTAKBANK", "LT",
    "M&M", "MARUTI", "NESTLEIND", "NTPC", "ONGC",
    "POWERGRID", "RELIANCE", "SBILIFE", "SBIN", "SHRIRAMFIN",
    "SUNPHARMA", "TATACONSUM", "TATASTEEL", "TCS", "TECHM",
    "TITAN", "TRENT", "ULTRACEMCO", "WIPRO", "BAJAJHLDNG",
]

def load_candles(kite, token, days=5):
    end = datetime.now()
    start = end - timedelta(days=days)
    candles = kite.historical_data(token, start, end, "5minute")
    if not candles:
        return None
    frame = pd.DataFrame(candles)
    if len(frame) < 55:
        return None
    return add_indicators(frame)

def main():
    load_dotenv()
    capital = float(os.getenv("CAPITAL_INR", "100000"))
    risk_pct = float(os.getenv("RISK_PER_TRADE_PCT", "0.5"))
    quote_refresh = max(5, int(os.getenv("QUOTE_REFRESH_SECONDS", "15")))
    candle_refresh = max(60, int(os.getenv("CANDLE_REFRESH_SECONDS", "300")))

    kite = KiteReadOnlyClient()
    print("Authenticated Kite session. Starting Nifty 50 LIVE QUOTE / ADVISORY mode.")
    print("READ-ONLY: no live orders will be placed.")
    instruments = kite.instruments("NSE")
    token_by_symbol = {
        item["tradingsymbol"]: item["instrument_token"]
        for item in instruments
        if item.get("exchange") == "NSE"
    }
    selected = [s for s in NIFTY50 if s in token_by_symbol]
    missing = sorted(set(NIFTY50) - set(selected))
    if missing:
        print("Symbols not found in current NSE instrument master:", ", ".join(missing))

    frames = {}
    last_candle_refresh = 0.0
    while True:
        now = time.monotonic()
        if now - last_candle_refresh >= candle_refresh or not frames:
            print("\nRefreshing 5-minute candles (one historical request per constituent)...")
            for symbol in selected:
                try:
                    frame = load_candles(kite, token_by_symbol[symbol])
                    if frame is not None:
                        frames[symbol] = frame
                except Exception as exc:
                    print(f"{symbol}: candle refresh failed: {exc}")
            last_candle_refresh = now

        keys = [f"NSE:{s}" for s in selected]
        try:
            quotes = kite.client.quote(keys) if keys else {}
        except Exception as exc:
            print("Live quote request failed:", exc)
            time.sleep(quote_refresh)
            continue

        rows = []
        for symbol in selected:
            quote = quotes.get(f"NSE:{symbol}", {})
            frame = frames.get(symbol)
            if not quote or frame is None:
                continue
            ltp = float(quote.get("last_price") or frame.iloc[-1]["close"])
            signal = generate_signal(symbol, frame, "intraday")
            # Advisory entry uses the live LTP; stop is a transparent 1.5% reference,
            # not an exchange order. Quantity is capped by both risk and available capital.
            stop = ltp * (0.985 if signal.action == "BUY" else 1.015)
            qty = position_size(capital, ltp, stop, risk_pct) if signal.action != "HOLD" else 0
            rows.append({
                "Symbol": symbol,
                "LTP": round(ltp, 2),
                "Change %": round(float(quote.get("net_change", 0.0)) / max(ltp - float(quote.get("net_change", 0.0)), 0.01) * 100, 2),
                "Signal": signal.action,
                "Ref stop": round(stop, 2) if signal.action != "HOLD" else "-",
                "Risk-sized qty": qty,
                "Time": datetime.now().strftime("%H:%M:%S"),
            })

        if rows:
            board = pd.DataFrame(rows).sort_values(
                ["Signal", "Change %"], ascending=[True, False]
            )
            print("\033[2J\033[H", end="")
            print("NIFTY 50 AI ADVISORY | LIVE QUOTES | SUGGESTIONS ONLY")
            print(f"Updated: {datetime.now():%Y-%m-%d %H:%M:%S} | Capital: ₹{capital:,.0f} | Risk/trade: {risk_pct}%")
            print("Signals use the latest fetched 5-minute candles; LTP refreshes every "
                  f"{quote_refresh}s; candles refresh every {candle_refresh}s.")
            print(board.to_string(index=False))
            print("\nResearch signals only; not guaranteed. Verify prices/liquidity and use your own judgement.")
        else:
            print("Waiting for sufficient 5-minute candle history and live quotes...")
        time.sleep(quote_refresh)

if __name__ == "__main__":
    main()
