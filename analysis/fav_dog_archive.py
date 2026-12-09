import numpy as np, pandas as pd
from scipy import sparse
from sklearn.linear_model import Ridge
from common import load_sbr, ats
g0 = load_sbr().dropna(subset=["close_spread_home", "home_margin"]).sort_values("date").reset_index(drop=True)
teams = pd.Index(sorted(set(g0.home_team) | set(g0.away_team))); n, k = len(g0), len(teams)
X = sparse.csr_matrix((np.column_stack([np.ones(n), -np.ones(n), (~g0.neutral).astype(float)]).ravel(),
    (np.repeat(np.arange(n), 3), np.column_stack([teams.get_indexer(g0.home_team), teams.get_indexer(g0.away_team), np.full(n, k)]).ravel())), shape=(n, k + 1))
y = -g0.close_spread_home.values; days = g0.date.values.astype("datetime64[D]").astype(np.int64); pred = np.full(n, np.nan)
for d in np.unique(days):
    lo, hi = np.searchsorted(days, d - 365), np.searchsorted(days, d)
    if hi - lo < 200: continue
    m = Ridge(alpha=0.1, fit_intercept=False).fit(X[lo:hi], y[lo:hi], sample_weight=0.5 ** ((d - days[lo:hi]) / 40))
    idx = np.where(days == d)[0]; pred[idx] = X[idx] @ m.coef_
g = g0.assign(pred=pred).dropna(subset=["pred", "open_spread_home"])
g["move"] = g.close_spread_home - g.open_spread_home
g = g[(g.move.abs() <= 6) & ~((np.sign(g.open_spread_home) == -np.sign(g.close_spread_home)) & (g.open_spread_home.abs() >= 3) & (g.close_spread_home.abs() >= 3))]
g["sig"] = g.pred + g.open_spread_home; g = g[(g.sig.abs() >= 2) & (g.sig.abs() <= 8)]
g["side"] = np.sign(g.sig); g["res"] = np.sign(g.home_margin + g.open_spread_home) * g.side
g["team_line"] = g.open_spread_home * g.side
g["role"] = np.where(g.team_line < 0, "we lay", "we take")
g["size"] = pd.cut(g.team_line.abs(), [-0.1, 4.5, 9.5, 14.5, 60], labels=["0-4.5", "5-9.5", "10-14.5", "15+"])
rows = []
for (role, size), s in g.groupby(["role", "size"], observed=True):
    a, dsc, hld = ats(s.res), ats(s[s.period == "discover"].res), ats(s[s.period == "holdout"].res)
    rows.append({"pick": role, "points": size, "n": a["n"], "win%": a["win%"], "2008-16": dsc["win%"], "2017-21": hld["win%"]})
print("== Archive 2008-21, all months, gap 2+, by side and size ==")
print(pd.DataFrame(rows).to_string(index=False))
for lbl, s in [("lay 10+", g[g.team_line <= -10]), ("take 10+", g[g.team_line >= 10]), ("lines under 10", g[g.team_line.abs() < 10])]:
    a = ats(s.res); print(f"{lbl:15s} n={a['n']} win%={a['win%']} z={a['z']}")
# Does a bigger gap rescue big favorites?
lay = g[g.team_line <= -10]
for lo_, hi_ in [(2, 3), (3, 4), (4, 8)]:
    s = lay[(lay.sig.abs() >= lo_) & (lay.sig.abs() < hi_)]; a = ats(s.res); print(f"lay 10+, gap {lo_}-{hi_}: n={a['n']} win%={a['win%']}")
