"""v1.1 picks on 2025-26 by size of gap (best first-seen line, 3h+ before tip, juice >= -120)."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "src")
sys.path.insert(0, "analysis")
os.environ.setdefault("ALPHA", "0.1")
from common import ats  # noqa: E402
import validate_2026_results as v  # noqa: E402

rows = v.rows[v.rows.mins_before >= 180]
first = rows.groupby(["event_id", "book"]).first().reset_index()
b = first.merge(v.g[["event_id", "pin_close", "pred"]], on="event_id").merge(v.res[["event_id", "home_margin"]], on="event_id")
b = b.dropna(subset=["pred", "home_spread", "home_margin"])
b["sig"] = b.pred + b.home_spread
b["side"] = np.sign(b.sig)
b["value"] = b.home_spread * b.side
price = pd.Series(np.where(b.side > 0, b.home_price, b.away_price), index=b.index).fillna(-110)
b = b[price >= -120]
best = b.sort_values("value", ascending=False).drop_duplicates("event_id")
best = best[best.sig.abs().between(2, 8)].copy()
best["res"] = np.sign(best.home_margin + best.home_spread) * best.side
best["clv"] = (best.home_spread - best.pin_close) * best.side
best["bucket"] = pd.cut(best.sig.abs(), [2, 2.5, 3, 4, 5, 8.01], right=False)
for k, s in best.groupby("bucket", observed=True):
    a = ats(s.res)
    print(f"gap {str(k):12s} n={a['n']:5d} win%={a['win%']}  clv={s.clv.mean():+.2f}")
for lo in (2, 2.5):
    s = best[best.sig.abs() >= lo]; a = ats(s.res)
    print(f"gap >= {lo}: n={a['n']} win%={a['win%']} roi%={a['roi%']}")

print("\nbig underdogs (taking 20+ points) vs the rest, gap 2.5+:")
best["dog_pts"] = best.home_spread * best.side  # points we receive (+) or lay (-)
for label, m in [("taking 20+", best.dog_pts >= 20), ("taking 10-19.5", best.dog_pts.between(10, 19.5)),
                 ("everything else", best.dog_pts < 10)]:
    for lo, hi in [(2.5, 5), (5, 8.01)]:
        s = best[m & (best.sig.abs() >= lo) & (best.sig.abs() < hi)]
        a = ats(s.res)
        print(f"  {label:16s} gap {lo}-{hi:<5} n={a['n']:4d} win%={a['win%']}  clv={s.clv.mean():+.2f}")
