"""Tune ridge strength on the 2008-21 archive only (2025-26 stays a clean test)."""
import numpy as np, pandas as pd
from scipy import sparse
from sklearn.linear_model import Ridge
from common import load_sbr, ats

g0 = load_sbr()
g0 = g0.dropna(subset=["close_spread_home", "home_margin"]).sort_values("date").reset_index(drop=True)
teams = pd.Index(sorted(set(g0.home_team) | set(g0.away_team)))
n, k = len(g0), len(teams)
X = sparse.csr_matrix((np.column_stack([np.ones(n), -np.ones(n), (~g0.neutral).astype(float)]).ravel(),
                       (np.repeat(np.arange(n), 3), np.column_stack([teams.get_indexer(g0.home_team), teams.get_indexer(g0.away_team), np.full(n, k)]).ravel())), shape=(n, k + 1))
y = -g0.close_spread_home.values
days = g0.date.values.astype("datetime64[D]").astype(np.int64)
rows = []
for alpha in [0.03, 0.1]:
    pred = np.full(n, np.nan); hcas = []
    for d in np.unique(days):
        lo, hi = np.searchsorted(days, d - 365), np.searchsorted(days, d)
        if hi - lo < 200: continue
        w = 0.5 ** ((d - days[lo:hi]) / 40)
        m = Ridge(alpha=alpha, fit_intercept=False).fit(X[lo:hi], y[lo:hi], sample_weight=w)
        idx = np.where(days == d)[0]; pred[idx] = X[idx] @ m.coef_; hcas.append(m.coef_[-1])
    g = g0.assign(pred=pred).dropna(subset=["pred", "open_spread_home"])
    g["move"] = g.close_spread_home - g.open_spread_home
    g = g[(g.move.abs() <= 6) & ~((np.sign(g.open_spread_home) == -np.sign(g.close_spread_home)) & (g.open_spread_home.abs() >= 3) & (g.close_spread_home.abs() >= 3))]
    g["sig"] = g.pred + g.open_spread_home
    g = g[g.sig.abs() <= 8]
    jf = g[g.month.isin([1, 2]) & (g.sig.abs() >= 2)]
    side = np.sign(jf.sig)
    res = np.sign(jf.home_margin + jf.open_spread_home) * side
    clv = -jf.move * side
    dog = ((side > 0) == (jf.open_spread_home > 0)).mean()
    a = ats(res)
    rows.append({"alpha": alpha, "median_HCA": round(np.median(hcas), 2), "pred_vs_close_MAE": round(np.mean(np.abs(g.pred + g.close_spread_home)), 2),
                 "JF_n": a["n"], "JF_win%": a["win%"], "JF_z": a["z"], "JF_clv": round(clv.mean(), 2), "dog%": round(100 * dog)})
    print(rows[-1], flush=True)
print(pd.DataFrame(rows).to_string(index=False))
