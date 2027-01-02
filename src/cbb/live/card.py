"""The betting board, and each user's card drawn from it.

build_board: every upcoming game the model has a number on, with each book's line and price on our side.
picks_for:   one user's card: the board filtered to their books, with the daily-card rules:
  - 2.5+ points of value at the best of their books, price -120 or better
  - no 20+ point underdogs in Nov-Dec
  - 3+ points = 2 units, 2.5-3 = 1 unit; a gap of 7+ drops to 1 unit (often news the model doesn't have)
  - bet down to = model line + 2.5 on our side; flag a market move of 1.5+ against us since open
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from cbb.live.model import Ratings
from cbb.live.run import (ADVERSE_MOVE, BIG_DOG_MONTHS, BIG_DOG_POINTS, MAX_JUICE, MIN_GAP,
                          OPEN_WINDOW_DAYS)

# Books users can bet at (Pinnacle is the model's input, not a user book).
BOOKS = {
    "fanduel": "FanDuel", "draftkings": "DraftKings", "betmgm": "BetMGM", "williamhill_us": "Caesars",
    "fanatics": "Fanatics", "betrivers": "BetRivers", "circasports": "Circa", "bovada": "Bovada",
    "betonlineag": "BetOnline",
}
ABBR = {
    "fanduel": "FD", "draftkings": "DK", "betmgm": "MGM", "williamhill_us": "CZR", "fanatics": "FAN",
    "betrivers": "BR", "circasports": "CIR", "bovada": "BOV", "betonlineag": "BOL",
}
BIG_GAP = 7.0
ET = "America/New_York"


def _orient(g: pd.DataFrame, home: str) -> pd.DataFrame:
    """Put every book's row on the same home team (the feed sometimes flips home/away at neutral sites)."""
    flip = (g.home_team != home).values
    if not flip.any():
        return g
    return g.assign(
        last_spread=np.where(flip, -g.last_spread, g.last_spread),
        first_spread=np.where(flip, -g.first_spread, g.first_spread),
        last_home_price=np.where(flip, g.last_away_price, g.last_home_price),
        last_away_price=np.where(flip, g.last_home_price, g.last_away_price),
    )


def build_board(lines: pd.DataFrame, games: pd.DataFrame, ratings: Ratings | None, now: pd.Timestamp,
                max_days: float = 3, fresh_minutes: float | None = None) -> list[dict]:
    """fresh_minutes: drop a book's line if it wasn't in the latest pull (the book took it down)."""
    if ratings is None or lines.empty:
        return []
    up = lines[(lines.commence_time > now) & (lines.commence_time <= now + pd.Timedelta(days=max_days))]
    if fresh_minutes is not None and len(up):
        up = up[up.last_ts >= up.last_ts.max() - pd.Timedelta(minutes=fresh_minutes)]
    gi = games.set_index("event_id") if len(games) else None
    out = []
    for eid, g in up.groupby("event_id"):
        x = g.sort_values("last_ts").iloc[-1]
        g = _orient(g, x.home_team)
        neutral = bool(gi.neutral.get(eid, False)) if gi is not None and eid in gi.index else False
        pred = ratings.home_margin(x.home_team, x.away_team, neutral)
        if np.isnan(pred):
            continue
        consensus = g.last_spread.median()
        side = np.sign(pred + consensus)
        if side == 0:
            continue
        opened_rows = g[g.first_ts >= g.commence_time - pd.Timedelta(days=OPEN_WINDOW_DAYS)]
        opened_rows = opened_rows if len(opened_rows) else g
        opened = opened_rows[opened_rows.first_ts == opened_rows.first_ts.min()].first_spread.median()
        books = {}
        for r in g[g.book.isin(BOOKS)].itertuples():
            if pd.isna(r.last_spread):
                continue
            price = r.last_home_price if side > 0 else r.last_away_price
            books[r.book] = {"line": float(r.last_spread * side), "price": float(price) if pd.notna(price) else -110.0}
        if not books:
            continue
        home = side > 0
        model = float(-pred * side)
        out.append({
            "event_id": eid, "commence_time": x.commence_time.isoformat(),
            "home_team": x.home_team, "away_team": x.away_team,
            "pick": x.home_team if home else x.away_team, "opp": x.away_team if home else x.home_team,
            "pick_side": "home" if home else "away", "neutral": neutral,
            "model": model, "down_to": model + MIN_GAP,
            "moved_against": float((consensus - opened) * side) if pd.notna(opened) else 0.0,
            "books": books,
        })
    return out


def picks_for(board: list[dict], books, now: pd.Timestamp | None = None, skip=(), min_gap: float = MIN_GAP) -> list[dict]:
    """A user's card. books: the books they bet at. skip: event ids they already bet or passed."""
    books, skip = set(books), set(skip)
    rows = []
    for gm in board:
        tip = pd.Timestamp(gm["commence_time"])
        if gm["event_id"] in skip or (now is not None and tip <= now):
            continue
        mine = {b: v for b, v in gm["books"].items() if b in books}
        ok = {b: v for b, v in mine.items() if v["price"] >= MAX_JUICE}
        if not ok:
            continue
        best_book = max(ok, key=lambda b: (ok[b]["line"], ok[b]["price"]))
        best = ok[best_book]
        gap = best["line"] - gm["model"]
        if gap < min_gap - 1e-9:
            continue
        if best["line"] >= BIG_DOG_POINTS and tip.tz_convert(ET).month in BIG_DOG_MONTHS:
            continue
        units = 2 if gap >= 3 - 1e-9 else 1
        flags = []
        if gap >= BIG_GAP:
            units = 1
            flags.append("Big gap: often news the model doesn't have. 1 unit.")
        if gm["moved_against"] >= ADVERSE_MOVE:
            flags.append(f"Line has moved {gm['moved_against']:.1f} pts against us since it opened.")
        eligible = sorted((b for b, v in ok.items() if v["line"] >= gm["down_to"] - 1e-9),
                          key=lambda b: (-ok[b]["line"], -ok[b]["price"]))
        rows.append({**gm, "best_book": best_book, "line": best["line"], "price": best["price"],
                     "gap": gap, "units": units, "flags": flags, "eligible": eligible, "mine": mine})
    return sorted(rows, key=lambda r: (r["commence_time"], -r["gap"]))


def fmt_line(x: float) -> str:
    return "PK" if abs(x) < 1e-9 else f"{x:+g}"


def fmt_price(x: float) -> str:
    return f"{x:+.0f}"
