import sys
import numpy as np, pandas as pd
exec(open("analysis/low_volume_confs.py").read().split("# ---- Totals strategy")[0].replace("print(", "(lambda *a, **k: None)("))
from common import ats
r["res_close"] = np.sign(r.home_margin + r.close_spread_home) * r.side
lv = r[r.lowvol & (r.sig.abs() >= 2)]
rows = []
for (yr), s in lv.groupby("season"):
    rows.append({"season": yr, "n": ats(s.res)["n"], "win%_vs_open": ats(s.res)["win%"], "win%_vs_close": ats(s.res_close)["win%"], "avg_clv": round(s.clv.mean(), 2)})
print("== SWAC/MEAC/NEC conf games, spread gap>=2, by season =="); print(pd.DataFrame(rows).to_string(index=False))
print("pooled vs CLOSE:", ats(lv.res_close))
lv2 = lv[lv.conf.isin(["SWAC", "NEC"])]
print("SWAC+NEC vs open:", ats(lv2.res), " vs close:", ats(lv2.res_close))
# Does the signal mostly pick favorites or dogs / home or away?
print("bet home %:", round(100 * (lv.side > 0).mean()), " bet favorite %:", round(100 * ((lv.side > 0) == (lv.open_spread_home < 0)).mean()))
