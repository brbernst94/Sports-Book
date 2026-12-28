"""Betting card for one ET date: best line across the user's books, 2.5+ off the model.

    python analysis/fd_card.py YYYY-MM-DD [--books fanduel,williamhill_us,fanatics]

Side is set by the model vs the consensus line; the line shown is the best number on that side
among the user's books with price -120 or better. No 20+ point underdogs in Nov-Dec.
Also shows each of the user's books' line so a better number at one book is visible.
"""
import argparse

import numpy as np
import pandas as pd

from cbb.live import ledger
from cbb.live.model import fit, pinnacle_closes
from cbb.live.run import BIG_DOG_MONTHS, BIG_DOG_POINTS, MAX_JUICE, OPEN_WINDOW_DAYS, SEASON_START, USER_BOOKS

ap = argparse.ArgumentParser()
ap.add_argument("day")
ap.add_argument("--books", default=",".join(USER_BOOKS))
ap.add_argument("--min-gap", type=float, default=2.5)
args = ap.parse_args()
books = args.books.split(",")
ABBR = {"fanduel": "FD", "williamhill_us": "CZR", "fanatics": "FAN"}

l = ledger.read_lines(since=SEASON_START)
games = ledger.read_games()
gi = games.set_index("event_id")
now = pd.Timestamp.now(tz="UTC")
r = fit(pinnacle_closes(l, games), now)
t = l[l.commence_time.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d") == args.day]
bet = set(pd.read_csv("ledger/bets.csv").event_id)

rows = []
for eid, g in t.groupby("event_id"):
    x = g.iloc[0]
    n = bool(gi.neutral.get(eid, False)) if eid in gi.index else False
    pred = r.home_margin(x.home_team, x.away_team, n)
    mine = g[g.book.isin(books)]
    if pd.isna(pred) or mine.empty:
        continue
    side = np.sign(pred + g.last_spread.median())
    mine = mine.assign(line=mine.last_spread * side,
                       price=np.where(side > 0, mine.last_home_price, mine.last_away_price))
    ok = mine[mine.price.fillna(-110) >= MAX_JUICE].sort_values(["line", "price"], ascending=False)
    if ok.empty:
        continue
    best = ok.iloc[0]
    gap = (pred * side) + best.line  # points of value on our side
    if gap < args.min_gap:
        continue
    if best.line >= BIG_DOG_POINTS and now.month in BIG_DOG_MONTHS:
        continue
    gr = g[g.first_ts >= g.commence_time - pd.Timedelta(days=OPEN_WINDOW_DAYS)]
    gr = gr if len(gr) else g
    earliest = gr[gr.first_ts == gr.first_ts.min()].first_spread.median()
    each = " ".join(f"{ABBR.get(b, b[:3])}:{ln:+.1f}({p:+.0f})" for b, ln, p in zip(mine.book, mine.line, mine.price))
    rows.append(dict(pick=x.home_team if side > 0 else x.away_team, opp=x.away_team if side > 0 else x.home_team,
                     home=side > 0, best_book=best.book, line=best.line, price=best.price,
                     model=round(-pred * side, 1), gap=round(gap, 1), down_to=round(-pred * side + args.min_gap, 1),
                     moved_against=round((g.last_spread.median() - earliest) * side, 1), neutral=n,
                     tip=x.commence_time.tz_convert("America/Denver").strftime("%a %-I:%M%p"),
                     hrs=round((x.commence_time - now).total_seconds() / 3600, 1), books=each, bet=eid in bet))

pd.set_option("display.width", 300)
df = pd.DataFrame(rows)
print(f"{t.event_id.nunique()} games on the board; {len(df)} qualify at {','.join(books)}")
if len(df):
    print(df.sort_values("gap", ascending=False).to_string(index=False))
