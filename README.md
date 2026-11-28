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
