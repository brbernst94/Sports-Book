"""Match Odds API events to ESPN games (start time + team-name similarity)."""

from __future__ import annotations

import re
from difflib import SequenceMatcher

import pandas as pd

_SUBS = [(r"\bst\b\.?", "state"), (r"\bsaint\b", "st"), (r"&", " and "), (r"\buniv\b\.?", ""),
         (r"\bumkc\b", "kansas city"), (r"\bkangaroos\b", "roos"), (r"\biupui\b", "iu indianapolis"),
         (r"\bgw\b", "george washington"), (r"\bliu\b", "long island university"), (r"\bint l\b", "international"),
         (r"\bchi\b", "chicago"), (r"\bantelopes\b", "lopes"), (r"\buconn\b", "connecticut"),
         (r"\bamerican eagles\b", "american university eagles"), (r"\(mn\)", ""), (r"\(pa\)", "pa"),
         (r"\bmn\b", "")]


def norm(name: str) -> str:
    s = str(name).lower().replace("'", "")
    s = re.sub(r"[^a-z0-9& ]", " ", s)
    for pat, rep in _SUBS:
        s = re.sub(pat, rep, s)
    return re.sub(r"\s+", " ", s).strip()


def sim(a: str, b: str) -> float:
    a, b = norm(a), norm(b)
    ta, tb = set(a.split()), set(b.split())
    jac = len(ta & tb) / max(1, len(ta | tb))
    return 0.5 * jac + 0.5 * SequenceMatcher(None, a, b).ratio()


def match_events(odds_games: pd.DataFrame, espn: pd.DataFrame, window_hours: float = 3.0,
                 min_score: float = 0.55, min_side: float = 0.5) -> pd.DataFrame:
    """odds_games: one row per event_id with commence_time, home_team, away_team.

    Returns event_id -> espn_id with match score and whether home/away were swapped.
    """
    espn = espn.sort_values("start").reset_index(drop=True)
    out = []
    for ev in odds_games.itertuples(index=False):
        lo = ev.commence_time - pd.Timedelta(hours=window_hours)
        hi = ev.commence_time + pd.Timedelta(hours=window_hours)
        cands = espn[(espn.start >= lo) & (espn.start <= hi)]
        best = (0.0, None, False)
        for c in cands.itertuples(index=False):
            hs, as_ = sim(ev.home_team, c.home_name), sim(ev.away_team, c.away_name)
            hx, ax = sim(ev.home_team, c.away_name), sim(ev.away_team, c.home_name)
            # both teams must match on their own, not just on average
            straight = (hs + as_) / 2 if min(hs, as_) >= min_side else 0.0
            swapped = (hx + ax) / 2 if min(hx, ax) >= min_side else 0.0
            if straight >= best[0]:
                best = (straight, c.espn_id, False)
            if swapped > best[0]:
                best = (swapped, c.espn_id, True)
        if best[1] is not None and best[0] >= min_score:
            out.append({"event_id": ev.event_id, "espn_id": best[1], "match_score": round(best[0], 3), "swapped": best[2]})
    m = pd.DataFrame(out)
    if len(m):  # one ESPN game per event: keep the best-scoring claim
        m = m.sort_values("match_score", ascending=False).drop_duplicates("espn_id").sort_index()
    return m
