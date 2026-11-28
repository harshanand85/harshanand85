import csv
from pathlib import Path
from datetime import datetime, timezone

class PaperLedger:
    def __init__(self, path="paper_trades.csv"):
        self.path = Path(path)

    def record(self, symbol, action, qty, price, stop, target, timeframe):
        if action not in {"BUY", "SELL"} or qty <= 0:
            raise ValueError("Paper ledger accepts BUY/SELL ideas with positive quantity only")
        new_file = not self.path.exists()
        with self.path.open("a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=[
                "timestamp_utc", "symbol", "action", "qty", "price", "stop", "target", "timeframe"
            ])
            if new_file:
                writer.writeheader()
            writer.writerow({
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "symbol": symbol, "action": action, "qty": qty, "price": price,
                "stop": stop, "target": target, "timeframe": timeframe
            })
