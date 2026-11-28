"""Read-only Nifty 50 live quote board with intraday and swing signals.

No order placement, modification, or cancellation is implemented here.
"""
import os
import time
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

from app.data.kite_client import KiteReadOnlyClient
from app.indicators import add_indicators
from app.signals import generate_signal
from app.risk import position_size

NIFTY50 = [
    "ADANIENT", "ADANIPORTS", "APOLLOHOSP", "ASIANPAINT", "AXISBANK",
    "BAJAJ-AUTO", "BAJFINANCE", "BAJAJFINSV", "BEL", "BHARTIARTL",
    "CIPLA", "COALINDIA", "DRREDDY", "EICHERMOT", "ETERNAL",
    "GRASIM", "HCLTECH", "HDFCBANK", "HDFCLIFE", "HEROMOTOCO",
    "HINDALCO", "HINDUNILVR", "ICICIBANK", "INDUSINDBK", "INFY",
    "ITC", "JIOFIN", "JSWSTEEL", "KOTAKBANK", "LT",
    "M&M", "MARUTI", "MAXHEALTH", "NESTLEIND", "NTPC",
    "ONGC", "POWERGRID", "RELIANCE", "SBILIFE", "SBIN",
    "SHRIRAMFIN", "SUNPHARMA", "TATACONSUM", "TATASTEEL", "TCS",
    "TECHM", "TITAN", "TRENT", "ULTRACEMCO", "WIPRO",
]


def fetch_frame(kite, token, interval, days, min_rows):
    end = datetime.now()
    start = end - timedelta(days=days)
    candles = kite.historical_data(token, start, end, interval)
    if not candles or len(candles) < min_rows:
        return None
    return add_indicators(pd.DataFrame(candles))


def main():
    # Force the latest local token to win over stale shell/Codespaces variables.
    load_dotenv(Path(".env"), override=True)
    capital = float(os.getenv("CAPITAL_INR", "100000"))
    risk_pct = float(os.getenv("RISK_PER_TRADE_PCT", "0.5"))
    quote_refresh = max(5, int(os.getenv("QUOTE_REFRESH_SECONDS", "15")))
    intraday_refresh = max(60, int(os.getenv("CANDLE_REFRESH_SECONDS", "300")))
    swing_refresh = max(900, int(os.getenv("SWING_REFRESH_SECONDS", "21600")))

    kite = KiteReadOnlyClient()
    try:
        profile = kite.verify()
    except Exception as exc:
        raise SystemExit(
            "Kite authentication check failed. Generate a fresh token with "
            "'python -m app.data.kite_login' and confirm the API key, API secret "
            "and access token all belong to the Nifty50 AI Advisory app. "
            f"Broker response: {exc}"
        ) from exc

    print(f"Kite session authenticated for {profile.get('user_name', 'Kite user')}.")
    print("READ-ONLY MODE: no live orders can be placed by this program.")

    instruments = kite.instruments("NSE")
    token_by_symbol = {
        item["tradingsymbol"]: item["instrument_token"]
        for item in instruments
        if item.get("exchange") == "NSE"
    }
    selected = [s for s in NIFTY50 if s in token_by_symbol]
    missing = sorted(set(NIFTY50) - set(selected))
    if missing:
        print("Not found in NSE instrument master:", ", ".join(missing))
    if not selected:
        raise SystemExit("No configured Nifty 50 symbols matched the NSE instrument master.")

    intraday_frames, swing_frames = {}, {}
    last_intraday = last_swing = 0.0

    while True:
        now = time.monotonic()
        if now - last_intraday >= intraday_refresh or not intraday_frames:
            print("Refreshing 5-minute candles for intraday analysis...")
            for symbol in selected:
                try:
                    frame = fetch_frame(kite, token_by_symbol[symbol], "5minute", 5, 55)
                    if frame is not None:
                        intraday_frames[symbol] = frame
                except Exception as exc:
                    print(f"{symbol} intraday candle error: {exc}")
                time.sleep(0.4)
            last_intraday = now

        if now - last_swing >= swing_refresh or not swing_frames:
            print("Refreshing daily candles for swing analysis...")
            for symbol in selected:
                try:
                    frame = fetch_frame(kite, token_by_symbol[symbol], "day", 180, 55)
                    if frame is not None:
                        swing_frames[symbol] = frame
                except Exception as exc:
                    print(f"{symbol} swing candle error: {exc}")
                time.sleep(0.12)
            last_swing = now

        try:
            quotes = kite.quote([f"NSE:{s}" for s in selected])
        except Exception as exc:
            print("Live quote request failed:", exc)
            time.sleep(quote_refresh)
            continue

        rows = []
        for symbol in selected:
            quote = quotes.get(f"NSE:{symbol}", {})
            intraday = intraday_frames.get(symbol)
            swing = swing_frames.get(symbol)
            if not quote or intraday is None:
                continue

            ltp = float(quote.get("last_price") or intraday.iloc[-1]["close"])
            intraday_signal = generate_signal(symbol, intraday, "intraday")
            swing_signal = generate_signal(symbol, swing, "swing") if swing is not None else None
            previous_close = float((quote.get("ohlc") or {}).get("close") or 0)
            change_pct = ((ltp - previous_close) / previous_close * 100) if previous_close else 0.0
            stop = ltp * 0.985 if intraday_signal.action == "BUY" else None
            qty = position_size(capital, ltp, stop, risk_pct) if stop else 0

            rows.append({
                "Symbol": symbol,
                "Live LTP": round(ltp, 2),
                "Day %": round(change_pct, 2),
                "Intraday": intraday_signal.action,
                "Swing": swing_signal.action if swing_signal else "WAIT",
                "Ref stop (BUY)": round(stop, 2) if stop else "-",
                "Indicative qty": qty,
            })

        print("\033[2J\033[H", end="")
        print("NIFTY 50 AI ADVISORY | LIVE QUOTES | SUGGESTIONS ONLY")
        print(
            f"Updated {datetime.now():%Y-%m-%d %H:%M:%S} | Capital ₹{capital:,.0f} "
            f"| Risk/trade {risk_pct}% | Quote refresh {quote_refresh}s"
        )
        print("Intraday signals use 5-minute candles; swing signals use daily candles.")
        print("SELL = bearish/avoid or review an existing holding; no short orders are placed.")
        if rows:
            board = pd.DataFrame(rows).sort_values(["Intraday", "Day %"], ascending=[True, False])
            print(board.to_string(index=False))
        else:
            print("No complete quote/candle rows yet. Check session validity and market data access.")
        print("\nResearch indicators are not guaranteed predictions. Verify before acting.")
        time.sleep(quote_refresh)


if __name__ == "__main__":
    main()
