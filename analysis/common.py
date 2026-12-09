"""Shared helpers for edge analysis."""
import numpy as np
import pandas as pd

BREAKEVEN = 110 / 210  # 52.38% at -110


def load_sbr() -> pd.DataFrame:
    g = pd.read_parquet("data/processed/sbr_games.parquet")
    g["month"] = g.date.dt.month
    g["period"] = np.where(g.season <= 2016, "discover", "holdout")
    return g


def ats(result: pd.Series) -> dict:
    """result: +1 win, -1 loss, 0 push. Returns n, win%, z vs 50%, ROI at -110."""
    r = result.dropna()
    w, l = (r > 0).sum(), (r < 0).sum()
    n = w + l
    if n == 0:
        return {"n": 0, "win%": np.nan, "z": np.nan, "roi%": np.nan}
    p = w / n
    return {
        "n": int(n),
        "win%": round(100 * p, 1),
        "z": round((p - 0.5) / np.sqrt(0.25 / n), 2),
        "roi%": round(100 * (w * (100 / 110) - l) / n, 1),
    }


def scan(df: pd.DataFrame, result_col: str, by: str) -> pd.DataFrame:
    rows = []
    for key, sub in df.groupby(by, observed=True):
        for per, s2 in [("all", sub)] + list(sub.groupby("period")):
            rows.append({by: key, "period": per, **ats(s2[result_col])})
    t = pd.DataFrame(rows).pivot(index=by, columns="period", values=["n", "win%", "z"])
    t.columns = [f"{a}_{b}" for a, b in t.columns]
    return t
