from dataclasses import dataclass

@dataclass
class Signal:
    symbol: str
    action: str
    last_price: float
    rationale: str
    timeframe: str

def generate_signal(symbol, frame, timeframe="intraday"):
    row = frame.iloc[-1]
    required = ["close", "ema20", "ema50", "rsi14", "macd", "macd_signal", "vwap"]
    if any(k not in row or row[k] != row[k] for k in required):
        return Signal(symbol, "HOLD", float(row["close"]), "Insufficient indicator history", timeframe)
    bullish = row.ema20 > row.ema50 and row.macd > row.macd_signal and row.rsi14 >= 50
    bearish = row.ema20 < row.ema50 and row.macd < row.macd_signal and row.rsi14 <= 50
    if timeframe == "intraday":
        bullish = bullish and row.close > row.vwap
        bearish = bearish and row.close < row.vwap
    if bullish:
        action, reason = "BUY", "EMA trend, MACD and RSI aligned bullishly" + ("; price above VWAP" if timeframe == "intraday" else "")
    elif bearish:
        action, reason = "SELL", "EMA trend, MACD and RSI aligned bearishly" + ("; price below VWAP" if timeframe == "intraday" else "")
    else:
        action, reason = "HOLD", "Trend and momentum conditions are not sufficiently aligned"
    return Signal(symbol, action, float(row.close), reason, timeframe)
