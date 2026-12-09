import numpy as np, pandas as pd
from common import ats
pd.set_option("display.width", 200)
d = pd.read_parquet("data/processed/sbr_with_ratings.parquet")
bad = (d.move.abs() > 6) | (d.open_total < 90) | ((np.sign(d.open_spread_home) == -np.sign(d.close_spread_home)) & (d.open_spread_home.abs() >= 3) & (d.close_spread_home.abs() >= 3))
d = d[~bad & (d.sig_mkt.abs() <= 8)].copy()
d["side"] = np.sign(d.sig_mkt)
d["res_open"] = np.sign(d.home_margin + d.open_spread_home) * d.side
d["res_close"] = np.sign(d.home_margin + d.close_spread_home) * d.side
d["clv"] = -d.move * d.side
d["sigbin"] = pd.cut(d.sig_mkt.abs(), [0, 1, 2, 3, 4, 6, 8])
d["phase"] = pd.cut(d.date.dt.month.map({11: 0, 12: 1, 1: 2, 2: 3, 3: 4, 4: 4}), [-1, 0, 1, 3, 4], labels=["Nov", "Dec", "Jan-Feb", "Mar"])
def table(df, by):
    rows = []
    for k, s in df.groupby(by, observed=True):
        for per, s2 in [("discover", s[s.period == "discover"]), ("holdout", s[s.period == "holdout"])]:
            a = ats(s2.res_open); rows.append({by: k, "period": per, "n": a["n"], "win%_vs_open": a["win%"], "z": a["z"], "avg_clv": round(s2.clv.mean(), 2), "win%_vs_close": ats(s2.res_close)["win%"]})
    return pd.DataFrame(rows).to_string(index=False)
print("== Bet opener toward market-rating side, by |signal| (points) ==")
print(table(d, "sigbin"))
print("\n== |signal| >= 2, by season phase ==")
print(table(d[d.sig_mkt.abs() >= 2], "phase"))
