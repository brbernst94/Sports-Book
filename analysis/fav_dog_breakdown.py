"""Do our picks underperform when we lay big numbers? (2025-26 out of sample, v1.1)"""
import os, numpy as np, pandas as pd
os.environ.setdefault("ALPHA", "0.1")
src = open("analysis/validate_2026_results.py").read().split("def report(")[0]
exec(src)
from common import ats
best = b.assign(value=b.home_spread * b.side).sort_values("value", ascending=False).drop_duplicates("event_id")
best = best[best.sig.abs() >= 2].copy()
best["team_line"] = best.home_spread * best.side          # line on our side (neg = we lay points)
best["role"] = np.where(best.team_line < 0, "we lay", "we take")
best["size"] = pd.cut(best.team_line.abs(), [-0.1, 4.5, 9.5, 14.5, 60], labels=["0-4.5", "5-9.5", "10-14.5", "15+"])
rows = []
for (role, size), s in best.groupby(["role", "size"], observed=True):
    a = ats(s.res); rows.append({"pick": role, "points": size, "n": a["n"], "win%": a["win%"], "roi%": a["roi%"], "avg_clv": round(s.clv.mean(), 2)})
print("== 2025-26, gap 2+, by side and size of line ==")
print(pd.DataFrame(rows).to_string(index=False))
for lbl, s in [("lay 10+", best[best.team_line <= -10]), ("everything else", best[best.team_line > -10])]:
    a = ats(s.res); print(f"{lbl:16s} n={a['n']} win%={a['win%']} roi%={a['roi%']} clv={s.clv.mean():.2f}")
best["mins"] = best.mins_before
for lbl, s in [("bet 3h+ before tip", best[best.mins >= 180]), ("bet <3h before tip", best[best.mins < 180])]:
    a = ats(s.res); print(f"{lbl:20s} n={a['n']} win%={a['win%']} roi%={a['roi%']}")
