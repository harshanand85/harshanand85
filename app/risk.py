def position_size(capital, entry, stop, risk_pct=0.5):
    if capital <= 0 or entry <= 0 or stop <= 0 or entry == stop:
        return 0
    risk_amount = capital * (risk_pct / 100)
    per_share_risk = abs(entry - stop)
    qty_by_risk = int(risk_amount // per_share_risk)
    qty_by_cash = int(capital // entry)
    return max(0, min(qty_by_risk, qty_by_cash))

def risk_summary(capital=100_000, risk_pct=0.5):
    return {
        "capital_inr": capital,
        "risk_per_trade_inr": capital * risk_pct / 100,
        "max_open_risk_inr": capital * 0.02,
        "mode": "PAPER_ONLY"
    }
