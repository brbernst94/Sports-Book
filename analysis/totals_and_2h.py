import numpy as np, pandas as pd
from scipy import sparse
from sklearn.linear_model import Ridge
from common import load_sbr, ats
pd.set_option("display.width", 200)

g = load_sbr()
# ---------- Totals: team "total propensity" ratings from prior closing totals ----------
t = g.dropna(subset=["close_total", "total_points"]).sort_values("date").reset_index(drop=True)
t = t[(t.close_total.between(90, 220))]
teams = pd.Index(sorted(set(t.home_team) | set(t.away_team)))
n, k = len(t), len(teams)
X = sparse.csr_matrix((np.ones(2 * n), (np.repeat(np.arange(n), 2), np.column_stack([teams.get_indexer(t.home_team), teams.get_indexer(t.away_team)]).ravel())), shape=(n, k))
days = t.date.values.astype("datetime64[D]").astype(np.int64)
pred = np.full(n, np.nan)
for d in np.unique(days):
    lo, hi = np.searchsorted(days, d - 365), np.searchsorted(days, d)
    if hi - lo < 200: continue
    w = 0.5 ** ((d - days[lo:hi]) / 40)
    y = t.close_total.values[lo:hi]; mu = np.average(y, weights=w)
    m = Ridge(alpha=2.0, fit_intercept=False).fit(X[lo:hi], y - mu, sample_weight=w)
    idx = np.where(days == d)[0]; pred[idx] = mu + X[idx] @ m.coef_
t["pred_total"] = pred
t = t.dropna(subset=["pred_total", "open_total"])
t["tmove"] = t.close_total - t.open_total
t = t[(t.tmove.abs() <= 10)]
t["tsig"] = t.pred_total - t.open_total
t["side"] = np.sign(t.tsig)  # +1 = over
t["res_open"] = np.sign(t.total_points - t.open_total) * t.side
t["clv"] = t.tmove * t.side
t["sigbin"] = pd.cut(t.tsig.abs(), [0, 2, 4, 6, 8, 12])
t["phase"] = t.date.dt.month.map({11: "Nov", 12: "Dec", 1: "Jan-Feb", 2: "Jan-Feb", 3: "Mar", 4: "Mar"})
print("corr(tsig, total move) = %.3f" % np.corrcoef(t.tsig, t.tmove)[0, 1])
def table(df, by, res="res_open"):
    rows = []
    for kk, s in df.groupby(by, observed=True):
        for per in ["discover", "holdout"]:
            s2 = s[s.period == per]; a = ats(s2[res])
            rows.append({by: kk, "period": per, "n": a["n"], "win%": a["win%"], "z": a["z"], "avg_clv": round(s2.clv.mean(), 2) if "clv" in s2 else None})
    return pd.DataFrame(rows).to_string(index=False)
print("== TOTALS: bet opener toward ratings, by |signal| ==")
print(table(t, "sigbin"))
print("\n== TOTALS: |signal|>=4 by phase ==")
print(table(t[t.tsig.abs() >= 4], "phase"))

# ---------- Second-half lines ----------
h = g.dropna(subset=["h2_spread_home", "h2_total", "close_spread_home", "home_h1", "away_h1"]).copy()
h = h[(h.h2_spread_home.abs() <= 25) & h.h2_total.between(40, 110)]
h["h1_margin"] = h.home_h1 - h.away_h1
h["h2_margin"] = (h.home_score - h.home_h1) - (h.away_score - h.away_h1)
h["pre_h2_exp"] = -h.close_spread_home / 2          # pregame expectation for 2H home margin
h["h1_surprise"] = h.h1_margin - (-h.close_spread_home / 2)
h["h2_line_shift"] = -h.h2_spread_home - h.pre_h2_exp  # how far the 2H line moved from pregame
h["h2_res_home"] = np.sign(h.h2_margin + h.h2_spread_home)
print("\n2H games:", len(h))
import statsmodels.api as sm
ols = sm.OLS(h.h2_margin + h.h2_spread_home, sm.add_constant(h[["h1_surprise", "h2_line_shift"]])).fit()
print(ols.summary().tables[1])
h["side"] = -np.sign(h.h1_surprise)  # fade the team that outplayed expectations in 1H
h["res"] = h.h2_res_home * h.side
h["surp_bin"] = pd.cut(h.h1_surprise.abs(), [0, 4, 8, 12, 16, 60])
print("== 2H SPREAD: fade the team that beat expectations in 1H ==")
print(table(h.assign(clv=np.nan), "surp_bin", "res"))
# 2H totals vs 1H scoring pace
h["h1_total"] = h.home_h1 + h.away_h1
h["h1_tot_surprise"] = h.h1_total - h.close_total / 2
h["h2_total_pts"] = h.total_points - h.h1_total
h["side_t"] = -np.sign(h.h1_tot_surprise)  # fade first-half pace
h["res_t"] = np.sign(h.h2_total_pts - h.h2_total) * h.side_t
h["tsurp_bin"] = pd.cut(h.h1_tot_surprise.abs(), [0, 5, 10, 15, 20, 80])
print("\n== 2H TOTAL: fade first-half scoring surprise ==")
print(table(h.assign(clv=np.nan), "tsurp_bin", "res_t"))
