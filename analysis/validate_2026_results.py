"""2025-26 out-of-sample test with real lines AND final scores.

- Ratings: leak-free ridge on Pinnacle closes (ESPN neutral-site flag for HCA).
- Bets: each book's first-seen spread, toward our rating when the gap is big.
- Graded two ways: ATS result at the price we'd have bet, and CLV vs Pinnacle close.
"""
import sys

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.linear_model import Ridge

sys.path.insert(0, "src")
sys.path.insert(0, "analysis")
from cbb.ingest.odds_lines import load_snapshots, spreads_home_side  # noqa: E402
from common import ats  # noqa: E402

pd.set_option("display.width", 220)
import os
ALPHA = float(os.environ.get("ALPHA", "2.0"))
LOWVOL = {"26": "SWAC", "16": "MEAC", "19": "NEC"}

rows = spreads_home_side(load_snapshots()).sort_values("snapshot_ts")
rows["mins_before"] = (rows.commence_time - rows.snapshot_ts).dt.total_seconds() / 60
rows = rows[rows.mins_before > 0]

# ---- results ----
espn = pd.read_parquet("data/processed/espn_games.parquet")
match = pd.read_parquet("data/processed/odds_espn_match.parquet")
res = match.merge(espn, on="espn_id")
res["home_margin"] = np.where(res.swapped, res.away_score - res.home_score, res.home_score - res.away_score)
res["h_conf"] = np.where(res.swapped, res.away_conf_id, res.home_conf_id)
res["a_conf"] = np.where(res.swapped, res.home_conf_id, res.away_conf_id)
res["conf"] = np.where(res.h_conf == res.a_conf, res.h_conf.map(LOWVOL), None)
res = res[res.completed][["event_id", "home_margin", "neutral", "conf", "h_conf", "a_conf"]]

# ---- Pinnacle close + leak-free ratings ----
pin = rows[(rows.book == "pinnacle") & (rows.mins_before <= 45)]
g = pin.groupby("event_id").last()[["commence_time", "home_team", "away_team", "home_spread"]].rename(columns={"home_spread": "pin_close"}).reset_index()
g = g.merge(res[["event_id", "neutral"]], on="event_id", how="left")
g["neutral"] = g.neutral.fillna(False).astype(bool)
g["et_date"] = g.commence_time.dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
g = g.sort_values("commence_time").reset_index(drop=True)
teams = pd.Index(sorted(set(g.home_team) | set(g.away_team)))
n, k = len(g), len(teams)
X = sparse.csr_matrix(
    (np.column_stack([np.ones(n), -np.ones(n), (~g.neutral).astype(float)]).ravel(),
     (np.repeat(np.arange(n), 3), np.column_stack([teams.get_indexer(g.home_team), teams.get_indexer(g.away_team), np.full(n, k)]).ravel())),
    shape=(n, k + 1))
days = g.et_date.values.astype("datetime64[D]").astype(np.int64)
pred = np.full(n, np.nan)
for d in np.unique(days):
    hi = np.searchsorted(days, d)
    if hi < 300:
        continue
    w = 0.5 ** ((d - days[:hi]) / 40)
    m = Ridge(alpha=ALPHA, fit_intercept=False).fit(X[:hi], -g.pin_close.values[:hi], sample_weight=w)
    idx = np.where(days == d)[0]
    pred[idx] = X[idx] @ m.coef_
g["pred"] = pred

# ---- bets at each book's first-seen line ----
first = rows.groupby(["event_id", "book"]).first().reset_index()
b = first.merge(g[["event_id", "pin_close", "pred", "et_date"]], on="event_id").merge(res, on="event_id")
b = b.dropna(subset=["pred", "home_spread", "home_margin"])
b["sig"] = b.pred + b.home_spread
b = b[b.sig.abs() <= 8]
b["side"] = np.sign(b.sig)
b["res"] = np.sign(b.home_margin + b.home_spread) * b.side
b["res_pin_close"] = np.sign(b.home_margin + b.pin_close) * b.side
b["clv"] = (b.home_spread - b.pin_close) * b.side
b["month"] = b.et_date.dt.month
b["jf"] = b.month.isin([1, 2])
b["grp"] = np.where(b.conf.notna(), "SWAC/MEAC/NEC", "Other D-I")
b["dog"] = (b.side > 0) == (b.home_spread > 0)


def report(df, label):
    out = []
    for (grp, months), s0 in [((gname, mname), s) for gname, gs in [("SWAC/MEAC/NEC", df[df.conf.notna()]), ("SWAC", df[df.conf == "SWAC"]), ("NEC", df[df.conf == "NEC"]), ("MEAC", df[df.conf == "MEAC"]), ("Other D-I", df[df.conf.isna()])]
                              for mname, s in [("all", gs), ("Jan-Feb", gs[gs.jf])]]:
        for thr in [2, 4]:
            s = s0[s0.sig.abs() >= thr]
            a, c = ats(s.res), ats(s.res_pin_close)
            out.append({"group": grp, "months": months, "gap>=": thr, "n": a["n"], "win%": a["win%"], "z": a["z"], "roi%": a["roi%"],
                        "avg_clv": round(s.clv.mean(), 2), "win%_at_pin_close": c["win%"], "dog%": round(100 * s.dog.mean())})
    print(f"\n== {label} ==")
    print(pd.DataFrame(out).to_string(index=False))


# One bet per game: use the single best first-seen number across books for our side.
b["value"] = b.home_spread * b.side
best = b.sort_values("value", ascending=False).drop_duplicates("event_id")
report(best, "2025-26: one bet per game at the best first-seen line across books")
report(b[b.book == "pinnacle"], "2025-26: Pinnacle first-seen line only")
report(b[b.book == "draftkings"], "2025-26: DraftKings first-seen line only")
