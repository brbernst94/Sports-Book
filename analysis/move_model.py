"""Can we predict the open->close move? If so, bet the opener for CLV."""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from common import load_sbr, ats
from ratings import daily_ratings

pd.set_option("display.width", 200)
g = load_sbr()
g = daily_ratings(g)
d = g.dropna(subset=["open_spread_home", "pred_mkt"]).copy()
d["open_home"] = -d.open_spread_home          # opener's predicted home margin
d["move"] = d.close_spread_home - d.open_spread_home   # + = moved toward away
d["sig_mkt"] = d.pred_mkt - d.open_home        # + = ratings like home more than the opener
d["sig_res"] = d.pred_res - d.open_home
# Data cleaning (archive errors: sign flips, totals in the spread cell).
bad = (d.move.abs() > 6) | (d.open_total < 90) | (
    (np.sign(d.open_spread_home) == -np.sign(d.close_spread_home))
    & (d.open_spread_home.abs() >= 3) & (d.close_spread_home.abs() >= 3))
print("dropped as data errors:", int(bad.sum()))
d = d[~bad]
# Bet-time sanity filter: a huge gap to our ratings usually means news we don't have.
d = d[d.sig_mkt.abs() <= 8]
d.to_parquet("data/processed/sbr_with_ratings.parquet", index=False)

print("games with ratings + opener:", len(d))
print("corr(sig_mkt, -move) = %.3f   corr(sig_res, -move) = %.3f" % (
    np.corrcoef(d.sig_mkt, -d.move)[0, 1], np.corrcoef(d.sig_res, -d.move)[0, 1]))
print("opener MAE vs result %.2f | pred_mkt MAE %.2f | pred_res MAE %.2f | close MAE %.2f" % (
    (d.home_margin - d.open_home).abs().mean(), (d.home_margin - d.pred_mkt).abs().mean(),
    (d.home_margin - d.pred_res).abs().mean(), (d.home_margin + d.close_spread_home).abs().mean()))

disc, hold = d[d.period == "discover"], d[d.period == "holdout"]
Xcols = ["sig_mkt", "sig_res"]
ols = sm.OLS(-disc.move, sm.add_constant(disc[Xcols])).fit()
print(ols.summary().tables[1])
for name, part in [("discover", disc), ("holdout", hold)]:
    pm = ols.predict(sm.add_constant(part[Xcols]))   # predicted move toward home
    part = part.assign(pm=pm)
    print(f"\n== {name}: bet opener on side of predicted move ==")
    rows = []
    for t in [0.25, 0.5, 0.75, 1.0, 1.5, 2.0]:
        s = part[part.pm.abs() >= t]
        side = np.sign(s.pm)  # +1 = bet home
        res_open = np.sign(s.home_margin + s.open_spread_home) * side
        clv = -s.move * side   # points of line moved in our favor
        rows.append({"thresh": t, **ats(res_open), "avg_clv_pts": round(clv.mean(), 2),
                     "beat_close%": round(100 * (clv > 0).mean(), 1),
                     "worse_close%": round(100 * (clv < 0).mean(), 1)})
    print(pd.DataFrame(rows).to_string(index=False))
