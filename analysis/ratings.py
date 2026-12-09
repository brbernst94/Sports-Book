"""Leak-free daily team ratings.

For each game date D, fit a weighted ridge regression on all games in the
prior 365 days (strictly before D), exponential recency decay:
    y = r_home - r_away + hca * (not neutral)
Two targets at once:
    mkt: -close_spread_home  (what the closing market thought)
    res: home_margin, capped at +/-25 (what actually happened)
Last season's games fade naturally over the off-season, acting as a prior.
"""
import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.linear_model import Ridge


def daily_ratings(g: pd.DataFrame, half_life_days=40, alpha=2.0, window_days=365) -> pd.DataFrame:
    g = g.dropna(subset=["close_spread_home", "home_margin"]).sort_values("date").reset_index(drop=True)
    teams = pd.Index(sorted(set(g.home_team) | set(g.away_team)))
    hi = teams.get_indexer(g.home_team)
    ai = teams.get_indexer(g.away_team)
    n, k = len(g), len(teams)
    rows = np.repeat(np.arange(n), 3)
    cols = np.column_stack([hi, ai, np.full(n, k)]).ravel()
    vals = np.column_stack([np.ones(n), -np.ones(n), (~g.neutral).astype(float)]).ravel()
    X = sparse.csr_matrix((vals, (rows, cols)), shape=(n, k + 1))
    Y = np.column_stack([-g.close_spread_home.values, g.home_margin.clip(-25, 25).values])
    days = g.date.values.astype("datetime64[D]").astype(np.int64)

    out = {}
    for d in np.unique(days):
        lo = np.searchsorted(days, d - window_days)
        hi_ = np.searchsorted(days, d)  # strictly before today
        if hi_ - lo < 200:
            continue
        w = 0.5 ** ((d - days[lo:hi_]) / half_life_days)
        m = Ridge(alpha=alpha, fit_intercept=False)
        m.fit(X[lo:hi_], Y[lo:hi_], sample_weight=w)
        out[d] = m.coef_  # shape (2, k+1)

    # Predict each game from that day's ratings.
    pred = np.full((n, 2), np.nan)
    for d, coef in out.items():
        idx = np.where(days == d)[0]
        pred[idx] = (X[idx] @ coef.T)
    g["pred_mkt"] = pred[:, 0]   # predicted home margin, market-based ratings
    g["pred_res"] = pred[:, 1]   # predicted home margin, results-based ratings
    # how much information the ratings have: weighted games for each team recently
    return g


def daily_total_ratings(g: pd.DataFrame, half_life_days=40, alpha=2.0, window_days=365) -> pd.DataFrame:
    """Leak-free 'total propensity' ratings from prior closing totals.

    close_total = league_mean + t_home + t_away. Returns g with pred_total.
    """
    t = g.dropna(subset=["close_total", "total_points"]).sort_values("date").reset_index(drop=True)
    t = t[t.close_total.between(90, 220)].reset_index(drop=True)
    teams = pd.Index(sorted(set(t.home_team) | set(t.away_team)))
    n, k = len(t), len(teams)
    X = sparse.csr_matrix(
        (np.ones(2 * n), (np.repeat(np.arange(n), 2),
         np.column_stack([teams.get_indexer(t.home_team), teams.get_indexer(t.away_team)]).ravel())),
        shape=(n, k))
    days = t.date.values.astype("datetime64[D]").astype(np.int64)
    y_all = t.close_total.values
    pred = np.full(n, np.nan)
    for d in np.unique(days):
        lo, hi = np.searchsorted(days, d - window_days), np.searchsorted(days, d)
        if hi - lo < 200:
            continue
        w = 0.5 ** ((d - days[lo:hi]) / half_life_days)
        mu = np.average(y_all[lo:hi], weights=w)
        m = Ridge(alpha=alpha, fit_intercept=False).fit(X[lo:hi], y_all[lo:hi] - mu, sample_weight=w)
        idx = np.where(days == d)[0]
        pred[idx] = mu + X[idx] @ m.coef_
    t["pred_total"] = pred
    return t
