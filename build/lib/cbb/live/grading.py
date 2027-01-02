"""Grade real bets: result, margin, dollars, and closing-line value.

Bets use the columns of ledger/bets.csv: event_id, commence_time, home_team, away_team, pick, pick_side,
line, price, stake, bonus_bet, result ('open' until graded), pin_close, clv, pick_margin, final, units, dollars.
The close is Pinnacle's last line within 6h of tip; if Pinnacle has none, the median of every book's
last pregame line. Both are put on the picked team's side by name, so a home/away flip can't invert them.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from cbb.live.model import CLOSE_MAX_HOURS


def pick_close(g: pd.DataFrame, pick: str) -> float:
    """Closing spread for `pick` from one event's line rows (nan if no books)."""
    if g.empty:
        return float("nan")
    s = np.where(g.home_team == pick, g.last_spread, np.where(g.away_team == pick, -g.last_spread, np.nan))
    g = g.assign(s=s).dropna(subset=["s"])
    pin = g[(g.book == "pinnacle") & ((g.commence_time - g.last_ts) <= pd.Timedelta(hours=CLOSE_MAX_HOURS))]
    if len(pin):
        return float(pin.s.iloc[0])
    return float(g.s.median()) if len(g) else float("nan")


def win_units(price: float) -> float:
    price = -110.0 if pd.isna(price) else float(price)
    return price / 100 if price > 0 else 100 / abs(price)


def grade_bets(b: pd.DataFrame, games: pd.DataFrame, lines: pd.DataFrame, now: pd.Timestamp) -> pd.DataFrame:
    """Return a copy of b with every open bet whose game has started updated. Unfinished games stay open."""
    b = b.copy()
    for c in ["final", "result"]:
        if c in b:
            b[c] = b[c].astype(object)
    for c in ["pin_close", "clv", "pick_margin", "units", "dollars"]:
        if c not in b:
            b[c] = np.nan
    gi = games.set_index("event_id") if len(games) else None
    todo = b[(b.result == "open") & (b.commence_time <= now)]
    if todo.empty:
        return b
    ev = lines[lines.event_id.isin(todo.event_id)]
    by_event = {e: g for e, g in ev.groupby("event_id")}
    for i, p in todo.iterrows():
        close = pick_close(by_event.get(p.event_id, ev.iloc[:0]), p.pick)
        if pd.notna(close):
            b.loc[i, "pin_close"] = close
            b.loc[i, "clv"] = p.line - close
        if gi is None or p.event_id not in gi.index or not bool(gi.loc[p.event_id, "completed"]):
            continue
        gm = gi.loc[p.event_id]
        if pd.isna(gm.home_score) or pd.isna(gm.away_score):
            continue
        m = gm.home_score - gm.away_score
        m = m if p.pick_side == "home" else -m
        r = int(np.sign(m + p.line))
        wu = win_units(p.price)
        bonus = str(p.get("bonus_bet")) == "True" or p.get("bonus_bet") is True or p.get("bonus_bet") == 1
        stake = float(p.stake) if pd.notna(p.stake) else 0.0
        b.loc[i, "pick_margin"] = m
        b.loc[i, "result"] = {1: "win", -1: "loss", 0: "push"}[r]
        b.loc[i, "units"] = wu if r > 0 else (-1.0 if r < 0 else 0.0)
        b.loc[i, "final"] = f"{p.away_team} {int(gm.away_score)} @ {p.home_team} {int(gm.home_score)}"
        b.loc[i, "dollars"] = wu * stake if r > 0 else ((0.0 if bonus else -stake) if r < 0 else 0.0)
    return b


def summary(b: pd.DataFrame) -> dict:
    d = b[b.result.isin(["win", "loss", "push"])]
    w, l, p = int((d.result == "win").sum()), int((d.result == "loss").sum()), int((d.result == "push").sum())
    risked = float(d.stake.fillna(0).sum())
    net = float(d.dollars.fillna(0).sum())
    clv = d.clv.dropna()
    return {"w": w, "l": l, "p": p, "net": net, "risked": risked,
            "roi": 100 * net / risked if risked else 0.0,
            "win_pct": 100 * w / (w + l) if (w + l) else 0.0,
            "clv": float(clv.mean()) if len(clv) else None,
            "open": int((b.result == "open").sum()),
            "open_stake": float(b[b.result == "open"].stake.fillna(0).sum())}
