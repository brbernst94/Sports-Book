"""FanDuel card for one ET date: games 2.5+ off the model (no 20+ pt dogs in Nov-Dec). Usage: python analysis/fd_card.py YYYY-MM-DD"""
import sys, pandas as pd, numpy as np
from cbb.live import ledger
from cbb.live.model import fit, pinnacle_closes
from cbb.live.run import SEASON_START
day = sys.argv[1]
l = ledger.read_lines(since=SEASON_START); games = ledger.read_games(); gi = games.set_index("event_id")
now = pd.Timestamp.now(tz="UTC"); r = fit(pinnacle_closes(l, games), now)
t = l[(l.commence_time.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")==day)]
bets = pd.read_csv("ledger/bets.csv"); bet = set(bets.event_id)
rows=[]
for eid, g in t.groupby("event_id"):
    x = g.iloc[0]; n = bool(gi.neutral.get(eid, False)) if eid in gi.index else False
    pred = r.home_margin(x.home_team, x.away_team, n)
    if pd.isna(pred): continue
    fd = g[g.book=="fanduel"]
    if fd.empty: continue
    f = fd.iloc[0]; gap = pred + f.last_spread; side = np.sign(gap)
    line = f.last_spread if side>0 else -f.last_spread; price = f.last_home_price if side>0 else f.last_away_price
    gr = g[g.first_ts >= g.commence_time - pd.Timedelta(days=3)]
    gr = gr if len(gr) else g
    earliest = gr[gr.first_ts==gr.first_ts.min()].first_spread.median()
    mv = (g.last_spread.median() - earliest)*side
    rows.append(dict(pick=x.home_team if side>0 else x.away_team, opp=x.away_team if side>0 else x.home_team, fd=line, price=price,
        model=round(-pred if side>0 else pred,1), gap=round(abs(gap),1), moved_against=round(mv,1), neutral=n,
        tip=x.commence_time.tz_convert("America/Denver").strftime("%a %-I:%M%p"), hrs=round((x.commence_time-now).total_seconds()/3600,1),
        conf=gi.conf.get(eid) if eid in gi.index else None, bet=eid in bet))
df = pd.DataFrame(rows)
if df.empty: print("no FanDuel lines yet"); raise SystemExit
df = df.sort_values("gap", ascending=False)
pd.set_option("display.width",250); print(len(df)); df = df[~((df.fd >= 20) & (now.month in (11, 12)))]  # Nov-Dec: no 20+ pt dogs
print(df[df.gap>=2.5].to_string(index=False))
