"""What price limit should we use? 2025-26, v1.1 picks (gap 2.5-8, 3h+ before tip, first-seen lines).

(a) best line across books under different price caps; (b) FanDuel only, by the price on our side.
ROI uses the actual price. Break-even: -110 52.4%, -115 53.5%, -120 54.5%, -125 55.6%, -130 56.5%.
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "src")
sys.path.insert(0, "analysis")
os.environ.setdefault("ALPHA", "0.1")
import io, contextlib  # noqa: E401,E402
with contextlib.redirect_stdout(io.StringIO()):
    import validate_2026_results as v  # noqa: E402

rows = v.rows[v.rows.mins_before >= 180]
first = rows.groupby(["event_id", "book"]).first().reset_index()
b = first.merge(v.g[["event_id", "pin_close", "pred"]], on="event_id").merge(v.res[["event_id", "home_margin"]], on="event_id")
b = b.dropna(subset=["pred", "home_spread", "home_margin"])
b["sig"] = b.pred + b.home_spread
b["side"] = np.sign(b.sig)
b["value"] = b.home_spread * b.side
b["price"] = pd.Series(np.where(b.side > 0, b.home_price, b.away_price), index=b.index).fillna(-110)
b["res"] = np.sign(b.home_margin + b.home_spread) * b.side
b["clv"] = (b.home_spread - b.pin_close) * b.side
b = b[b.sig.abs().between(2.5, 8)].copy()


def units(s):
    win = np.where(s.price > 0, s.price / 100, 100 / s.price.abs())
    return np.where(s.res > 0, win, np.where(s.res < 0, -1.0, 0.0))


def show(label, s):
    d = s[s.res != 0]
    u = units(d)
    print(f"  {label:22s} n={len(d):5d} win%={100 * (d.res > 0).mean():5.1f}  avg price={d.price.mean():6.1f}  roi={100 * u.mean():+5.1f}%  clv={s.clv.mean():+.2f}")


print("(a) best line across books, price cap:")
for cap in [-110, -115, -120, -125, -130, -140, -1000]:
    c = b[b.price >= cap].sort_values(["value", "price"], ascending=False).drop_duplicates("event_id")
    show("none" if cap == -1000 else f"{cap} or better", c)

print("\n(b) FanDuel only, by price on our side:")
fd = b[b.book == "fanduel"]
for lo, hi in [(-110, 999), (-115, -111), (-120, -116), (-125, -121), (-135, -126), (-999, -136)]:
    show(f"{lo} to {hi}" if hi < 999 else "-110 or better", fd[(fd.price >= lo) & (fd.price <= hi)])

print("\n(c) one book only, all prices (gap 2.5-8):")
for bk, s in b.groupby("book"):
    show(bk, s)
print("\n(d) best of FanDuel + one other book:")
for other in ["draftkings", "betmgm", "williamhill_us", "betrivers", "bovada"]:
    s = b[b.book.isin(["fanduel", other])].sort_values(["value", "price"], ascending=False).drop_duplicates("event_id")
    show(f"fanduel+{other}", s)
