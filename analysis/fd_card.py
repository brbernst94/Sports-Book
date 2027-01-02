"""Betting card for one ET date: best line across the user's books, 2.5+ off the model.

    python analysis/fd_card.py YYYY-MM-DD [--books fanduel,williamhill_us,fanatics]

Side is set by the model vs the consensus line; the line shown is the best number on that side
among the user's books with price -120 or better. No 20+ point underdogs in Nov-Dec.
Also shows each of the user's books' line so a better number at one book is visible.
Rules live in cbb.live.card (shared with the website).
"""
import argparse

import pandas as pd

from cbb.live import ledger
from cbb.live.card import ABBR, build_board, picks_for
from cbb.live.model import fit, pinnacle_closes
from cbb.live.run import SEASON_START, USER_BOOKS

ap = argparse.ArgumentParser()
ap.add_argument("day")
ap.add_argument("--books", default=",".join(USER_BOOKS))
ap.add_argument("--min-gap", type=float, default=2.5)
args = ap.parse_args()
books = args.books.split(",")

l = ledger.read_lines(since=SEASON_START)
games = ledger.read_games()
now = pd.Timestamp.now(tz="UTC")
r = fit(pinnacle_closes(l, games), now)
day = l[l.commence_time.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d") == args.day]
bet = set(pd.read_csv(ledger.LEDGER / "bets.csv", dtype={"event_id": str}).event_id)
board = build_board(day, games, r, now, max_days=30)
rows = [dict(pick=p["pick"], opp=p["opp"], home=p["pick_side"] == "home", best_book=p["best_book"], line=p["line"],
             price=p["price"], model=round(p["model"], 1), gap=round(p["gap"], 1), down_to=round(p["down_to"], 1),
             moved_against=round(p["moved_against"], 1), neutral=p["neutral"],
             tip=pd.Timestamp(p["commence_time"]).tz_convert("America/Denver").strftime("%a %-I:%M%p"),
             hrs=round((pd.Timestamp(p["commence_time"]) - now).total_seconds() / 3600, 1),
             books=" ".join(f"{ABBR.get(b, b[:3])}:{v['line']:+.1f}({v['price']:+.0f})" for b, v in p["mine"].items()),
             bet=p["event_id"] in bet)
        for p in picks_for(board, books, now, min_gap=args.min_gap)]

pd.set_option("display.width", 300)
df = pd.DataFrame(rows)
print(f"{day.event_id.nunique()} games on the board; {len(df)} qualify at {','.join(books)}")
if len(df):
    print(df.sort_values("gap", ascending=False).to_string(index=False))
