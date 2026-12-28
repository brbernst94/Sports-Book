"""Grade open real bets in ledger/bets.csv; print one ET date and the running FanDuel total. Usage: python analysis/grade_bets.py YYYY-MM-DD"""
import sys, numpy as np, pandas as pd
from cbb.live import ledger
from cbb.live.model import pinnacle_closes
b = pd.read_csv("ledger/bets.csv")
for c in ["placed_ts","commence_time"]: b[c] = pd.to_datetime(b[c], utc=True, format="mixed")
for c in ["final","result"]: b[c] = b[c].astype(object)
games = ledger.read_games().set_index("event_id")
closes = pinnacle_closes(ledger.read_lines(since="2026-12-01")).set_index("event_id").close
now = pd.Timestamp.now(tz="UTC")
for i, p in b[b.result=="open"].iterrows():
    if p.commence_time > now: continue
    home = p.pick_side=="home"
    if p.event_id in closes.index:
        c = closes[p.event_id] if home else -closes[p.event_id]; b.loc[i,"pin_close"]=c; b.loc[i,"clv"]=p.line-c
    if p.event_id in games.index and bool(games.loc[p.event_id,"completed"]):
        g = games.loc[p.event_id]; m = g.home_score-g.away_score; m = m if home else -m; r = np.sign(m+p.line)
        wu = p.price/100 if p.price>0 else 100/abs(p.price); bonus = str(p.bonus_bet)=="True"
        b.loc[i,["pick_margin","result","units"]] = [m, {1:"win",-1:"loss",0:"push"}[int(r)], wu if r>0 else (-1.0 if r<0 else 0.0)]
        b.loc[i,"final"] = f"{p.away_team} {int(g.away_score)} @ {p.home_team} {int(g.home_score)}"
        b.loc[i,"dollars"] = wu*p.stake if r>0 else ((0.0 if bonus else -p.stake) if r<0 else 0.0)
    else: print("not final:", p.pick)
b.to_csv("ledger/bets.csv", index=False)
day = sys.argv[1]
d = b[b.commence_time.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")==day]
pd.set_option("display.width",250)
print(d[["pick","line","price","stake","bonus_bet","result","pick_margin","clv","dollars"]].to_string())
print("night $", round(d.dollars.sum(),2), "| by stake:", d.groupby("stake").dollars.sum().round(2).to_dict())
fd = b[b.book.isin(["fanduel", "williamhill_us", "fanatics"]) & (b.placed_ts >= "2026-12-09 12:00")]
print("tracked total since 12/9 (FanDuel + Caesars + Fanatics):", round(fd.dollars.fillna(0).sum(),2))
