"""Which 'opener' should the adverse-move skip use? (2025-26, real snapshots)

Live rule today: skip when median(current lines) - median(each book's first line) moved 1.5+ against us.
Problem: books that post AFTER news never 'move', so the median opener hides the move (UConn/Kansas 12/12).
Alternative: measure from the earliest-posted lines (the game's first snapshot).
Picks emulate the live feed: v1.1 gap 2-8 at the best first-seen line, >=3h before tip, juice >= -120.
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "src")
sys.path.insert(0, "analysis")
import os
os.environ.setdefault("ALPHA", "0.1")
from common import ats  # noqa: E402
import validate_2026_results as v  # noqa: E402  (builds ratings, rows, res)

rows, g, res = v.rows, v.g, v.res
rows = rows[rows.mins_before >= 180]
first = rows.groupby(["event_id", "book"]).first().reset_index()
b = first.merge(g[["event_id", "pin_close", "pred"]], on="event_id").merge(res[["event_id", "home_margin", "conf"]], on="event_id")
b = b.dropna(subset=["pred", "home_spread", "home_margin"])
b["sig"] = b.pred + b.home_spread
b["side"] = np.sign(b.sig)
b["value"] = b.home_spread * b.side
price = np.where(b.side > 0, b.home_price, b.away_price)
b = b[pd.Series(price, index=b.index).fillna(-110) >= -120]
best = b.sort_values("value", ascending=False).drop_duplicates("event_id")
best = best[best.sig.abs().between(2, 8)].copy()

snaps = rows[rows.event_id.isin(best.event_id)][["event_id", "book", "snapshot_ts", "home_spread"]]
first_ts = snaps.groupby("event_id").snapshot_ts.min()
out = []
for _, p in best.iterrows():
    s = snaps[(snaps.event_id == p.event_id) & (snaps.snapshot_ts <= p.snapshot_ts)]
    cur = s.groupby("book").home_spread.last().median()
    med_open = s.groupby("book").home_spread.first().median()
    earliest = s[s.snapshot_ts == first_ts[p.event_id]].home_spread.median()
    out.append((p.event_id, (cur - med_open) * p.side, (cur - earliest) * p.side))
m = pd.DataFrame(out, columns=["event_id", "mv_median_open", "mv_earliest"])
best = best.merge(m, on="event_id")
best["res"] = np.sign(best.home_margin + best.home_spread) * best.side
best["clv"] = (best.home_spread - best.pin_close) * best.side

old = best.mv_median_open >= 1.5
new = best.mv_earliest >= 1.5
for label, mask in [("all v1.1 picks", best.index == best.index), ("kept by current rule", ~old), ("kept by earliest-open rule", ~new),
                    ("skipped by current rule", old), ("skipped by earliest-open rule", new), ("NEW skips (earliest only)", new & ~old)]:
    s = best[mask]
    a = ats(s.res)
    print(f"{label:30s} n={a['n']:5d} win%={a['win%']}  clv={s.clv.mean():+.2f}")

print("\nby size of move against us before the pick (earliest-open measure):")
best["mv_bin"] = pd.cut(best.mv_earliest, [-99, -1.5, -0.25, 0.25, 1.5, 3, 99], labels=["toward us 1.5+", "toward us", "none", "against <1.5", "against 1.5-3", "against 3+"])
for k, s in best.groupby("mv_bin", observed=True):
    a = ats(s.res)
    print(f"  {k:16s} n={a['n']:5d} win%={a['win%']}  clv={s.clv.mean():+.2f}")
