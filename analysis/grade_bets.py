"""Grade open real bets in ledger/bets.csv; print one ET date and the running total since 12/9.

    python analysis/grade_bets.py YYYY-MM-DD

CLV falls back to the median of every book's last pregame line when Pinnacle has no close.
Grading rules live in cbb.live.grading (shared with the website).
"""
import sys

import pandas as pd

from cbb.live import ledger
from cbb.live.grading import grade_bets

path = ledger.LEDGER / "bets.csv"
b = pd.read_csv(path, dtype={"event_id": str})
for c in ["placed_ts", "commence_time"]:
    b[c] = pd.to_datetime(b[c], utc=True, format="mixed")
now = pd.Timestamp.now(tz="UTC")
lines = ledger.read_lines(since=(b[b.result == "open"].commence_time.min() - pd.Timedelta(days=1)).strftime("%Y-%m-%d")
                          if (b.result == "open").any() else None)
b = grade_bets(b, ledger.read_games(), lines, now)
for p in b[(b.result == "open") & (b.commence_time <= now)].pick:
    print("not final:", p)
b.to_csv(path, index=False)
day = sys.argv[1]
d = b[b.commence_time.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d") == day]
pd.set_option("display.width", 250)
print(d[["pick", "line", "price", "stake", "bonus_bet", "result", "pick_margin", "clv", "dollars"]].to_string())
print("night $", round(d.dollars.sum(), 2), "| by stake:", d.groupby("stake").dollars.sum().round(2).to_dict())
fd = b[b.book.isin(["fanduel", "williamhill_us", "fanatics"]) & (b.placed_ts >= "2026-12-09 12:00")]
print("tracked total since 12/9 (FanDuel + Caesars + Fanatics):", round(fd.dollars.fillna(0).sum(), 2))
