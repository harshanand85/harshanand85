import os
import numpy as np
import pandas as pd
from dotenv import load_dotenv
from app.indicators import add_indicators
from app.signals import generate_signal
from app.risk import risk_summary

def demo_frame(n=120):
    rng = np.random.default_rng(7)
    close = 1000 + np.cumsum(rng.normal(0.15, 2.0, n))
    dates = pd.date_range(end=pd.Timestamp.now().floor("min"), periods=n, freq="5min")
    return pd.DataFrame({
        "date": dates, "open": close, "high": close + rng.uniform(0.2, 2, n),
        "low": close - rng.uniform(0.2, 2, n), "close": close,
        "volume": rng.integers(1000, 10000, n)
    })

def main():
    load_dotenv()
    capital = float(os.getenv("CAPITAL_INR", "100000"))
    print("Nifty 50 AI Advisory — DEMO / PAPER MODE")
    print(risk_summary(capital))
    data = add_indicators(demo_frame())
    print(generate_signal("DEMO", data, "intraday"))

if __name__ == "__main__":
    main()
