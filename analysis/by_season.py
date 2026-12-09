import numpy as np, pandas as pd, sys
sys.argv = ["x"]
exec(open("analysis/totals_and_2h.py").read().split("# ---------- Second-half lines")[0].replace('print(', 'None and print('))
from common import ats
s = t[(t.tsig.abs() >= 4) & (t.phase == "Jan-Feb")].copy()
s["res_close"] = np.sign(s.total_points - s.close_total) * s.side
rows = []
for yr, x in s.groupby("season"):
    a, b = ats(x.res_open), ats(x.res_close)
    rows.append({"season": yr, "n": a["n"], "win%_vs_open": a["win%"], "win%_vs_close": b["win%"], "avg_clv": round(x.clv.mean(), 2), "over_bets%": round(100 * (x.side > 0).mean())})
print("== TOTALS Jan-Feb |signal|>=4, by season ==")
print(pd.DataFrame(rows).to_string(index=False))
a = ats(s.res_close); print("all seasons vs CLOSE:", a)
