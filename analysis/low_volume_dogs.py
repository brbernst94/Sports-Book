import numpy as np, pandas as pd
exec(open("analysis/low_volume_confs.py").read().split("# ---- How soft is the opener?")[0].replace("print(", "(lambda *a, **k: None)("))
from common import ats
c = g.dropna(subset=["close_spread_home", "home_margin"]).copy()
c = c[c.close_spread_home != 0]
c["dog_res_close"] = np.sign(c.home_margin + c.close_spread_home) * np.where(c.close_spread_home > 0, 1, -1)
c["dog_res_open"] = np.where(c.open_spread_home.notna() & (c.open_spread_home != 0),
                             np.sign(c.home_margin + c.open_spread_home) * np.where(c.open_spread_home > 0, 1, -1), np.nan)
c["size"] = pd.cut(c.close_spread_home.abs(), [0, 4, 8, 12, 60])
c["home_dog"] = c.close_spread_home > 0
rows = []
for grp, s in [("LowVol all", c[c.lowvol]), ("SWAC", c[c.conf == "SWAC"]), ("NEC", c[c.conf == "NEC"]), ("MEAC", c[c.conf == "MEAC"]), ("Other", c[~c.lowvol])]:
    for sz, s2 in [("all", s)] + list(s.groupby("size", observed=True)):
        a, b = ats(s2.dog_res_close), ats(s2.dog_res_open)
        rows.append({"group": grp, "dog spread": str(sz), "n": a["n"], "dog win% vs close": a["win%"], "z": a["z"], "dog win% vs open": b["win%"]})
print("== Underdogs ATS ==")
print(pd.DataFrame(rows).to_string(index=False))
lv = c[c.lowvol & (c.season >= 2019)]
print("\nLowVol 2019-21 dogs by season:", lv.groupby("season").dog_res_close.apply(lambda s: ats(s)["win%"]).to_dict())
print("LowVol home dogs:", ats(c[c.lowvol & c.home_dog].dog_res_close), " road dogs:", ats(c[c.lowvol & ~c.home_dog].dog_res_close))
