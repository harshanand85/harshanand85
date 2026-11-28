# Nifty50 AI Advisory

A research and paper-trading starter for NSE Nifty 50 equities using Python and Zerodha Kite Connect.

## Safety defaults
- Suggestions only; no live order placement.
- `PAPER_TRADING=true` by default.
- Never put Kite credentials or access tokens in source control.
- Signals are research outputs, not guaranteed predictions or investment advice.

## Setup
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Fill `.env` locally with your Kite API key/secret. Generate the daily access token through the official Kite login flow; do not share it in chat.

## Run
```bash
python -m app.main
```

Without credentials, the app runs a demo using synthetic OHLCV data. With credentials, it can fetch instruments and historical candles after a valid session is configured. This starter intentionally does not submit orders.

## Project structure
- `app/data/kite_client.py`: read-only Kite integration
- `app/indicators.py`: EMA, RSI, MACD, VWAP
- `app/signals.py`: transparent rule-based BUY/SELL/HOLD signals
- `app/risk.py`: position sizing and risk checks
- `app/paper.py`: paper-trade ledger
- `app/main.py`: demo entry point
- `app/live_advisory.py`: live read-only Nifty 50 quote board and intraday/swing signals


## Connect your Zerodha Kite account (locally)
1. Install dependencies and create your local `.env` from `.env.example`.
2. Add your Kite API key and API secret to `.env` on your own computer. Never paste them into chat or commit `.env`.
3. Run `python -m app.data.kite_login` and complete the official Zerodha login in your browser. Paste the `request_token` into the local terminal when prompted. The script saves the daily access token to `.env`.
4. Run `python -m app.data.kite_connection_test` to verify authenticated read-only connectivity.

Kite access tokens are time-limited and normally need to be generated again for a new trading day. This repository cannot authenticate your brokerage account until you complete those local steps. No order-placement functionality is included.
