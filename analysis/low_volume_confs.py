"""Focus on the least-bet conferences: SWAC, MEAC, NEC.

Same leak-free ratings as before (built on all D-I games), evaluated only on
games between two teams from the same low-volume conference.
"""
import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, "src")
from cbb.ingest.sbr import ESPN_TO_SBR
from common import load_sbr, ats
from ratings import daily_ratings, daily_total_ratings
pd.set_option("display.width", 220)

mem = json.load(open("data/raw/espn/conf_membership.json"))
names = mem.pop("_team_names")
conf_of = {}  # (season, sbr_name) -> conf
for key, ids in mem.items():
    conf, yr = key.split(":")
    for tid in ids:
        sbr = ESPN_TO_SBR.get(names[tid])
        if sbr:
            conf_of[(int(yr), sbr)] = conf

g = load_sbr()
g["hc"] = [conf_of.get((s, t)) for s, t in zip(g.season, g.home_team)]
g["ac"] = [conf_of.get((s, t)) for s, t in zip(g.season, g.away_team)]
g["conf"] = np.where(g.hc.notna() & (g.hc == g.ac), g.hc, None)
g["grp"] = np.where(g.conf.notna(), "LowVol:" + g.conf.astype(str), "Other")
g["lowvol"] = g.conf.notna()

print("== Lined conference games per season ==")
print(g[g.lowvol].groupby(["conf", "season"]).size().unstack(fill_value=0).to_string())

# ---- How soft is the opener? ----
s = g.dropna(subset=["open_spread_home", "close_spread_home", "home_margin"])
s = s[(s.close_spread_home - s.open_spread_home).abs() <= 6]
s = s.assign(open_err=(s.home_margin + s.open_spread_home).abs(), close_err=(s.home_margin + s.close_spread_home).abs(),
             move=(s.close_spread_home - s.open_spread_home).abs())
print("\n== Spread opener vs close accuracy ==")
print(s.groupby("grp").agg(n=("move", "size"), open_MAE=("open_err", "mean"), close_MAE=("close_err", "mean"),
                           avg_move=("move", "mean"), moved_2plus=("move", lambda x: 100 * (x >= 2).mean())).round(2).to_string())

# ---- Spread strategy: bet opener toward market ratings ----
r = daily_ratings(g)
r = r.dropna(subset=["open_spread_home", "pred_mkt"])
r["move"] = r.close_spread_home - r.open_spread_home
bad = (r.move.abs() > 6) | (r.open_total < 90) | ((np.sign(r.open_spread_home) == -np.sign(r.close_spread_home)) & (r.open_spread_home.abs() >= 3) & (r.close_spread_home.abs() >= 3))
r = r[~bad]
r["sig"] = r.pred_mkt + r.open_spread_home
r = r[r.sig.abs() <= 8]
r["side"] = np.sign(r.sig)
r["res"] = np.sign(r.home_margin + r.open_spread_home) * r.side
r["clv"] = -r.move * r.side
r["jf"] = r.month.isin([1, 2])

# ---- Totals strategy ----
t = daily_total_ratings(g)
t = t.dropna(subset=["pred_total", "open_total"])
t["tmove"] = t.close_total - t.open_total
t = t[t.tmove.abs() <= 10]
t["sig"] = t.pred_total - t.open_total
t["side"] = np.sign(t.sig)
t["res"] = np.sign(t.total_points - t.open_total) * t.side
t["clv"] = t.tmove * t.side
t["jf"] = t.month.isin([1, 2])


def table(df, label, thresholds):
    rows = []
    for grp, s0 in [("LowVol (all 3)", df[df.lowvol]), ("Other", df[~df.lowvol])] + [(c, df[df.conf == c]) for c in ["SWAC", "MEAC", "NEC"]]:
        for months, s1 in [("all", s0), ("Jan-Feb", s0[s0.jf])]:
            for thr in thresholds:
                s2 = s1[s1.sig.abs() >= thr]
                a = ats(s2.res)
                h = ats(s2[s2.period == "holdout"].res)
                rows.append({"group": grp, "months": months, "gap>=": thr, "n": a["n"], "win%": a["win%"], "z": a["z"], "roi%": a["roi%"],
                             "avg_clv": round(s2.clv.mean(), 2), "holdout_n": h["n"], "holdout_win%": h["win%"]})
    print(f"\n== {label} ==")
    print(pd.DataFrame(rows).to_string(index=False))


table(r, "SPREADS: bet opener toward our ratings", [2, 4])
table(t, "TOTALS: bet opener toward our ratings", [3, 5])
