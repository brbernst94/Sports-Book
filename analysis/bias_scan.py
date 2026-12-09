"""Static closing-line bias scan on SBR 2008-2021.

Discover on 2008-2016, hold out 2017-2021. An angle only counts if it is on
the same side of 50% in both periods and the holdout beats the 52.38% bar.
"""
import numpy as np
import pandas as pd
from common import load_sbr, scan

pd.set_option("display.width", 200)
g = load_sbr()
c = g.dropna(subset=["close_spread_home", "home_margin"]).copy()
err = c.home_margin + c.close_spread_home
c["home_res"] = np.sign(err)
c["fav_is_home"] = c.close_spread_home < 0
c["fav_spread"] = c.close_spread_home.abs()
c["fav_res"] = np.where(c.fav_is_home, c.home_res, -c.home_res)
c.loc[c.close_spread_home == 0, "fav_res"] = np.nan
c["dog_res"] = -c.fav_res
c["fav_bucket"] = pd.cut(c.fav_spread, [0, 3, 6, 9, 12, 16, 20, 60], right=True)
c["site"] = np.where(c.neutral, "neutral", np.where(c.fav_is_home, "home_fav", "road_fav"))

print("== Favorite ATS by closing spread size ==")
print(scan(c, "fav_res", "fav_bucket").to_string())
print("\n== Favorite ATS by site ==")
print(scan(c, "fav_res", "site").to_string())
print("\n== Home team ATS by month ==")
print(scan(c[~c.neutral], "home_res", "month").to_string())
print("\n== Favorite ATS by month ==")
print(scan(c, "fav_res", "month").to_string())
c["site_size"] = c.site + "_" + pd.cut(c.fav_spread, [0, 6, 12, 60]).astype(str)
print("\n== Favorite ATS by site x size ==")
print(scan(c, "fav_res", "site_size").to_string())

# Totals
t = g.dropna(subset=["close_total", "total_points"]).copy()
t["over_res"] = np.sign(t.total_points - t.close_total)
t["tot_bucket"] = pd.cut(t.close_total, [0, 125, 135, 145, 155, 300])
print("\n== Over ATS by closing total ==")
print(scan(t, "over_res", "tot_bucket").to_string())
print("\n== Over by month ==")
print(scan(t, "over_res", "month").to_string())

# Line movement: does following the open->close move still win vs the close?
m = c.dropna(subset=["open_spread_home"]).copy()
m["move"] = m.close_spread_home - m.open_spread_home  # negative = moved toward home
m["follow_res"] = np.where(m.move < 0, m.home_res, np.where(m.move > 0, -m.home_res, np.nan))
m["move_bucket"] = pd.cut(m.move.abs(), [0, 0.75, 1.75, 3, 30])
print("\n== Betting WITH the move, graded at the CLOSE ==")
print(scan(m, "follow_res", "move_bucket").to_string())
m["home_res_open"] = np.sign(m.home_margin + m.open_spread_home)
m["follow_res_open"] = np.where(m.move < 0, m.home_res_open, np.where(m.move > 0, -m.home_res_open, np.nan))
print("\n== Betting WITH the move, graded at the OPEN (i.e. if you'd known) ==")
print(scan(m, "follow_res_open", "move_bucket").to_string())
