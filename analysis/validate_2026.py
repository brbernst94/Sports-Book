"""Out-of-sample check on 2025-26 with real book data (The Odds API).

Truth = Pinnacle's last pregame spread. For every book's first-seen line
("opener" in our snapshots), bet toward our market-rating number and measure
closing line value (CLV) in points against Pinnacle's close.

No neutral-site flag in this feed, so the main test is Jan-Feb (conference
play, almost all true home games).
"""
import sys

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.linear_model import Ridge

sys.path.insert(0, "src")
from cbb.ingest.odds_lines import load_snapshots, spreads_home_side  # noqa: E402

pd.set_option("display.width", 200)

rows = spreads_home_side(load_snapshots()).sort_values("snapshot_ts")
rows["mins_before"] = (rows.commence_time - rows.snapshot_ts).dt.total_seconds() / 60

pin = rows[(rows.book == "pinnacle") & (rows.mins_before <= 45)]
pin_close = pin.groupby("event_id").last()[["commence_time", "home_team", "away_team", "home_spread"]]
pin_close = pin_close.rename(columns={"home_spread": "pin_close"}).reset_index()
pin_close["et_date"] = pin_close.commence_time.dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()

# ---- Leak-free market ratings from Pinnacle closes ----
g = pin_close.sort_values("commence_time").reset_index(drop=True)
teams = pd.Index(sorted(set(g.home_team) | set(g.away_team)))
n, k = len(g), len(teams)
X = sparse.csr_matrix(
    (np.column_stack([np.ones(n), -np.ones(n), np.ones(n)]).ravel(),
     (np.repeat(np.arange(n), 3),
      np.column_stack([teams.get_indexer(g.home_team), teams.get_indexer(g.away_team), np.full(n, k)]).ravel())),
    shape=(n, k + 1))
days = g.et_date.values.astype("datetime64[D]").astype(np.int64)
pred = np.full(n, np.nan)
for d in np.unique(days):
    hi = np.searchsorted(days, d)
    if hi < 300:
        continue
    w = 0.5 ** ((d - days[:hi]) / 40)
    m = Ridge(alpha=2.0, fit_intercept=False).fit(X[:hi], -g.pin_close.values[:hi], sample_weight=w)
    idx = np.where(days == d)[0]
    pred[idx] = X[idx] @ m.coef_
g["pred_home_margin"] = pred
print(f"Pinnacle-closed games: {n:,}; with ratings: {np.isfinite(pred).sum():,}")
print("ratings-vs-Pinnacle-close MAE: %.2f pts" % np.nanmean(np.abs(g.pred_home_margin + g.pin_close)))

# ---- Each book's first-seen line ----
first = rows[rows.mins_before > 0].groupby(["event_id", "book"]).first().reset_index()
first = first.merge(g[["event_id", "pin_close", "pred_home_margin", "et_date"]], on="event_id")
first = first.dropna(subset=["pred_home_margin", "home_spread"])
first["hours_before"] = first.mins_before / 60
first["sig"] = first.pred_home_margin + first.home_spread     # + = we like home vs this line
first["side"] = np.sign(first.sig)
first["clv_vs_pin"] = (first.home_spread - first.pin_close) * first.side  # pts gained vs Pinnacle close
first = first[first.sig.abs() <= 8]
first["month"] = first.et_date.dt.month
first["phase"] = first.month.map({11: "Nov", 12: "Dec", 1: "Jan-Feb", 2: "Jan-Feb", 3: "Mar", 4: "Mar"})


def summarize(df, by):
    out = df.groupby(by, observed=True).agg(
        n=("clv_vs_pin", "size"),
        avg_clv=("clv_vs_pin", "mean"),
        beat_pin_close=("clv_vs_pin", lambda s: 100 * (s > 0).mean()),
        worse=("clv_vs_pin", lambda s: 100 * (s < 0).mean()),
        hrs_before=("hours_before", "median"),
    )
    return out.round(2)


print("\n== Opener -> bet toward ratings when gap >= 2 pts, CLV vs Pinnacle close, by book (all months) ==")
print(summarize(first[first.sig.abs() >= 2], "book").sort_values("avg_clv", ascending=False).to_string())
print("\n== Same, by phase (all books pooled) ==")
print(summarize(first[first.sig.abs() >= 2], "phase").to_string())
first["sigbin"] = pd.cut(first.sig.abs(), [0, 1, 2, 3, 4, 6, 8])
print("\n== Pinnacle's own first-seen line, by gap size ==")
print(summarize(first[first.book == "pinnacle"], "sigbin").to_string())
print("\n== DraftKings + FanDuel first-seen line, by gap size ==")
print(summarize(first[first.book.isin(["draftkings", "fanduel"])], "sigbin").to_string())

# ---- Stale retail lines near tip vs Pinnacle close ----
near = rows[(rows.mins_before > 0) & (rows.mins_before <= 45) & (rows.book != "pinnacle")]
near = near.groupby(["event_id", "book"]).last().reset_index().merge(pin_close[["event_id", "pin_close"]], on="event_id")
near["diff"] = near.home_spread - near.pin_close
print("\n== Near tip: share of retail lines off Pinnacle's close by >= 1 pt ==")
print(near.groupby("book").apply(lambda s: pd.Series({"n": len(s), "off_1pt%": 100 * (s["diff"].abs() >= 1).mean(), "off_2pt%": 100 * (s["diff"].abs() >= 2).mean()}), include_groups=False).round(1).to_string())
